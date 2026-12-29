"""Phase 2A reading orchestration, independent of provider implementation."""

from __future__ import annotations

import random
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.knowledge.releases import KNOWLEDGE_V1
from app.models.enums import CardRole, PublicationStatus, ReadingSelectionMode, ReadingStatus, ReviewStatus, SourceRelationshipType, SpreadPosition
from app.models.oracle_card import CardSymbol, OracleCard
from app.models.reading import Reading, ReadingCardDraw, ReadingTradition
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.models.tradition import Tradition
from app.providers.base import ReadingProvider
from app.schemas.readings import CardProviderInput, ProviderReadingOutput, ReadingCreateRequest, ReadingResponse, ReadingTraditionResponse, ReadingCardResponse
from app.services.review_workflow import has_reviewed_historical_evidence, is_valid_interpretation_content


class ReadingEngineError(Exception):
    status_code = 422


class InvalidTraditionSelection(ReadingEngineError):
    pass


class InsufficientEligibleCards(ReadingEngineError):
    status_code = 409


class ProviderGenerationError(ReadingEngineError):
    status_code = 503


@dataclass(frozen=True)
class Candidate:
    card: OracleCard
    association: CardSymbol
    symbol: Symbol
    tradition: Tradition


class ReadingEngine:
    def __init__(self, provider: ReadingProvider, rng: random.Random | random.SystemRandom | None = None) -> None:
        self.provider = provider
        self.rng = rng or random.SystemRandom()

    def create(self, session: Session, request: ReadingCreateRequest, *, tradition_ids: list[UUID] | None = None) -> Reading:
        selected = self._select_traditions(session, request, tradition_ids)
        assignments = self._assign_positions(selected)
        pools = {tradition.id: self._eligible_cards(session, tradition.id) for tradition in selected}
        if any(not pools[tradition.id] for tradition in selected):
            raise InsufficientEligibleCards("one or more selected traditions has no eligible cards")

        drawn: list[tuple[SpreadPosition, UUID, Candidate]] = []
        used: set[UUID] = set()
        for position, tradition in assignments:
            available = [candidate for candidate in pools[tradition.id] if candidate.card.id not in used]
            if not available:
                raise InsufficientEligibleCards("not enough distinct eligible cards for the requested spread")
            candidate = self.rng.choice(available)
            used.add(candidate.card.id)
            drawn.append((position, tradition.id, candidate))

        provider_inputs = [self._provider_input(position, candidate) for position, _, candidate in drawn]
        try:
            output = ProviderReadingOutput.model_validate(
                self.provider.generate(request.question, provider_inputs)
            )
            if [item.card_id for item in output.cards] != [item.card_id for item in provider_inputs]:
                raise ValueError("provider changed the preselected card set or order")
        except Exception as exc:
            if isinstance(exc, ReadingEngineError):
                raise
            raise ProviderGenerationError("reading provider failed") from exc

        reading = Reading(
            question=request.question,
            selection_mode=request.mode,
            knowledge_version=KNOWLEDGE_V1,
            prompt_version=getattr(self.provider, "prompt_version", "mock-prompt-v1"),
            model_version=self.provider.version,
            provider_name=self.provider.name,
            provider_version=self.provider.version,
            overall_reading=output.overall_reading,
        )
        session.add(reading)
        session.flush()
        for index, tradition in enumerate(selected):
            session.add(ReadingTradition(reading_id=reading.id, tradition_id=tradition.id, role=CardRole.PRIMARY if index == 0 else CardRole.SUPPORTING, display_order=index))
        for index, ((position, tradition_id, candidate), interpretation) in enumerate(zip(drawn, output.cards, strict=True)):
            session.add(ReadingCardDraw(
                reading_id=reading.id,
                card_id=candidate.card.id,
                contributing_tradition_id=tradition_id,
                draw_order=index,
                spread_position_code=position,
                interpretation_text=interpretation.interpretation_text,
                oracle_verse=interpretation.oracle_verse,
                symbol_meaning=interpretation.symbol_meaning,
                personal_connection=interpretation.personal_connection,
                light=interpretation.light,
                shadow=interpretation.shadow,
                guidance=interpretation.guidance,
                reflection_question=interpretation.reflection_question,
                card_title_snapshot=candidate.card.name,
                symbol_label_snapshot=candidate.symbol.canonical_name,
                presentation_snapshot=self._knowledge_snapshot(candidate),
            ))
        # Child rows must be inserted while the parent is still in progress;
        # the database trigger intentionally rejects writes under completed readings.
        session.flush()
        reading.status = ReadingStatus.COMPLETED
        session.commit()
        session.refresh(reading)
        return reading

    def draw_again(self, session: Session, reading_id: UUID) -> Reading:
        original = session.scalar(select(Reading).options(selectinload(Reading.traditions)).where(Reading.id == reading_id))
        if original is None:
            raise KeyError("reading not found")
        request = ReadingCreateRequest(question=original.question or "", mode=original.selection_mode or ReadingSelectionMode.ORACLE_DECIDE)
        return self.create(session, request, tradition_ids=[item.tradition_id for item in sorted(original.traditions, key=lambda item: item.display_order)])

    @staticmethod
    def load(session: Session, reading_id: UUID) -> Reading | None:
        return session.scalar(
            select(Reading)
            .options(selectinload(Reading.traditions), selectinload(Reading.draws))
            .where(Reading.id == reading_id)
        )

    def _select_traditions(self, session: Session, request: ReadingCreateRequest, fixed_ids: list[UUID] | None) -> list[Tradition]:
        if request.mode is ReadingSelectionMode.CHOOSE_TRADITIONS:
            ids = fixed_ids if fixed_ids is not None else request.tradition_ids
            if not ids or len(ids) > 3 or len(set(ids)) != len(ids):
                raise InvalidTraditionSelection("choose_traditions requires 1–3 unique traditions")
            traditions = list(session.scalars(select(Tradition).where(Tradition.id.in_(ids))).all())
            by_id = {tradition.id: tradition for tradition in traditions}
            if len(by_id) != len(ids):
                raise InvalidTraditionSelection("one or more traditions do not exist")
            return [by_id[tradition_id] for tradition_id in ids]

        if fixed_ids is None and request.tradition_ids:
            raise InvalidTraditionSelection("oracle_decide does not accept tradition_ids")

        candidates = list(session.scalars(select(Tradition).order_by(Tradition.code)).all())
        if fixed_ids is not None:
            by_id = {tradition.id: tradition for tradition in candidates}
            if not fixed_ids or any(tradition_id not in by_id for tradition_id in fixed_ids):
                raise InvalidTraditionSelection("saved tradition selection is invalid")
            return [by_id[tradition_id] for tradition_id in fixed_ids]
        words = set(request.question.lower().split())
        available = [tradition for tradition in candidates if ReadingEngine._eligible_cards(session, tradition.id)]
        scored = sorted(available, key=lambda tradition: (-(len(words & set(tradition.code.replace('-', ' ').split()))), tradition.code))
        if not scored:
            raise InsufficientEligibleCards("no traditions have eligible cards")
        return scored[:3]

    @staticmethod
    def _assign_positions(traditions: list[Tradition]) -> list[tuple[SpreadPosition, Tradition]]:
        if len(traditions) == 1:
            return [(SpreadPosition.ROOT, traditions[0]), (SpreadPosition.VEIL, traditions[0]), (SpreadPosition.WAY, traditions[0])]
        if len(traditions) == 2:
            return [(SpreadPosition.ROOT, traditions[0]), (SpreadPosition.VEIL, traditions[1]), (SpreadPosition.WAY, traditions[0])]
        return [(SpreadPosition.ROOT, traditions[0]), (SpreadPosition.VEIL, traditions[1]), (SpreadPosition.WAY, traditions[2])]

    @staticmethod
    def _eligible_cards(session: Session, tradition_id: UUID) -> list[Candidate]:
        statement = select(CardSymbol).join(CardSymbol.card).join(CardSymbol.symbol).options(
            joinedload(CardSymbol.card), joinedload(CardSymbol.symbol).joinedload(Symbol.tradition),
            joinedload(CardSymbol.symbol).selectinload(Symbol.symbol_sources).joinedload(SymbolSource.source),
        ).where(
            CardSymbol.role == CardRole.PRIMARY,
            OracleCard.publication_status == PublicationStatus.PUBLISHED,
            Symbol.tradition_id == tradition_id,
            Symbol.publication_status == PublicationStatus.PUBLISHED,
            Symbol.modern_interpretation_review_status == ReviewStatus.REVIEWED,
        )
        return [
            Candidate(card=association.card, association=association, symbol=association.symbol, tradition=association.symbol.tradition)
            for association in session.scalars(statement).all()
            if has_reviewed_historical_evidence(association.symbol)
            and is_valid_interpretation_content(association.card)
        ]

    @staticmethod
    def _provider_input(position: SpreadPosition, candidate: Candidate) -> CardProviderInput:
        return CardProviderInput(card_id=candidate.card.id, card_title=candidate.card.name, symbol_label=candidate.symbol.canonical_name, tradition_name=candidate.tradition.name, position=position, historical_evidence=ReadingEngine._historical_context(candidate), modern_interpretation={"text": candidate.symbol.modern_interpretation, "review_status": candidate.symbol.modern_interpretation_review_status.value}, editorial_content=candidate.card.interpretation_content)

    @staticmethod
    def _historical_context(candidate: Candidate) -> dict:
        if candidate.symbol.historical_evidence_review_status is not ReviewStatus.REVIEWED:
            return {"verified": False, "status": candidate.symbol.historical_evidence_review_status.value}
        sources = [link.source for link in candidate.symbol.symbol_sources if link.relationship_type in (SourceRelationshipType.HISTORICAL_EVIDENCE, SourceRelationshipType.TRANSLATION_EVIDENCE) and link.source.publication_status is PublicationStatus.PUBLISHED and link.source.evidence_review_status is ReviewStatus.REVIEWED]
        if not sources:
            return {"verified": False, "status": "no_reviewed_source"}
        return {"verified": True, "historical_context": candidate.symbol.historical_context, "primary_source_meaning": candidate.symbol.primary_source_meaning, "sources": [{"citation_key": source.citation_key, "claim_supported": source.claim_supported} for source in sources]}

    @staticmethod
    def _knowledge_snapshot(candidate: Candidate) -> dict:
        return {"historical_evidence": ReadingEngine._historical_context(candidate), "modern_interpretation": {"text": candidate.symbol.modern_interpretation, "review_status": candidate.symbol.modern_interpretation_review_status.value}, "creative_interpretation": {"source": "mock-provider"}}


def reading_response(reading: Reading) -> ReadingResponse:
    traditions = [ReadingTraditionResponse(tradition_id=item.tradition_id, role=item.role.value, display_order=item.display_order) for item in sorted(reading.traditions, key=lambda item: item.display_order)]
    cards = []
    for draw in sorted(reading.draws, key=lambda item: item.draw_order):
        interpretation = {
            "card_id": draw.card_id, "interpretation_text": draw.interpretation_text or "", "symbol_meaning": draw.symbol_meaning,
            "personal_connection": draw.personal_connection, "light": draw.light, "shadow": draw.shadow, "guidance": draw.guidance,
            "reflection_question": draw.reflection_question, "oracle_verse": draw.oracle_verse,
        }
        cards.append(ReadingCardResponse(position=draw.spread_position_code, card_title=draw.card_title_snapshot, symbol_label=draw.symbol_label_snapshot, contributing_tradition_id=draw.contributing_tradition_id, **interpretation))
    return ReadingResponse(id=reading.id, question=reading.question or "", mode=reading.selection_mode, knowledge_version=reading.knowledge_version, provider_name=reading.provider_name or "", provider_version=reading.provider_version or "", overall_reading=reading.overall_reading or "", traditions=traditions, cards=cards)
