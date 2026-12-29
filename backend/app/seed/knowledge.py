"""Conservative, idempotent seed data for the initial knowledge release."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    CardRole,
    HistoricalNameType,
    PublicationStatus,
    ReviewStatus,
    SourceRelationshipType,
    SourceType,
)
from app.models.oracle_card import CardSymbol, OracleCard
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.models.tradition import Tradition


_SYMBOL_SEEDS = (
    {
        "tradition_code": "iching",
        "tradition_name": "I Ching",
        "tradition_description": "A seed taxonomy entry; historical evidence review is pending.",
        "slug": "gen",
        "canonical_name": "Gen — 艮 — Hexagram 52",
        "category": "hexagram",
        "historical_context": "Conservative seed framing for a symbol associated with I Ching Hexagram 52; historical evidence review is pending.",
        "primary_source_meaning": "No source-backed meaning asserted in this seed; evidence review is pending.",
        "misuse_constraints": "Do not present this seed as a verified translation, original text, or universal meaning.",
        "historical_name_status": HistoricalNameType.UNCERTAIN,
        "modern_interpretation": "A restrained modern reflection on stillness may be developed after review.",
        "source_key": "seed-iching-gen-pending-review",
        "source_title": "Evidence record pending review: Gen",
        "source_relationship": SourceRelationshipType.CONTEXTUAL_REFERENCE,
    },
    {
        "tradition_code": "alchemy-hermetic",
        "tradition_name": "Alchemy & Hermetic",
        "tradition_description": "A seed taxonomy entry; historical evidence review is pending.",
        "slug": "solve-et-coagula",
        "canonical_name": "Solve et Coagula",
        "category": "maxim",
        "historical_context": "Conservative seed framing for an alchemical and Hermetic phrase; historical evidence review is pending.",
        "primary_source_meaning": "No source-backed meaning asserted in this seed; evidence review is pending.",
        "misuse_constraints": "Do not treat this phrase as a verified universal formula or attribute it to an unspecified source.",
        "historical_name_status": HistoricalNameType.UNCERTAIN,
        "modern_interpretation": "A restrained modern reflection on transformation may be developed after review.",
        "source_key": "seed-alchemy-solve-et-coagula-pending-review",
        "source_title": "Evidence record pending review: Solve et Coagula",
        "source_relationship": SourceRelationshipType.CONTEXTUAL_REFERENCE,
    },
    {
        "tradition_code": "elder-futhark",
        "tradition_name": "Elder Futhark",
        "tradition_description": "A seed taxonomy entry; historical evidence review is pending.",
        "slug": "raidho",
        "canonical_name": "Raidho — ᚱ",
        "category": "rune",
        "historical_context": "Modern reconstruction framing only for the rune name Raidho and sign ᚱ; historical evidence review is pending.",
        "primary_source_meaning": "No source-backed meaning asserted in this seed; evidence review is pending.",
        "misuse_constraints": "Do not present this modern reconstruction as an original text, translation, or settled historical meaning.",
        "historical_name_status": HistoricalNameType.MODERN_RECONSTRUCTION,
        "modern_name": "Raidho (modern reconstruction)",
        "modern_interpretation": "Modern reconstruction framing only: a possible reflection on movement may be developed after review.",
        "source_key": "seed-elder-futhark-raidho-pending-review",
        "source_title": "Evidence record pending review: Raidho",
        "source_relationship": SourceRelationshipType.MODERN_INTERPRETATION,
    },
)


def _get_or_create_tradition(session: Session, seed: dict[str, object]) -> Tradition:
    code = seed["tradition_code"]
    tradition = session.scalar(select(Tradition).where(Tradition.code == code))
    if tradition is None:
        tradition = Tradition(
            code=code,
            name=seed["tradition_name"],
            description=seed["tradition_description"],
        )
        session.add(tradition)
        session.flush()
    return tradition


def _get_or_create_source(session: Session, seed: dict[str, object]) -> Source:
    citation_key = seed["source_key"]
    source = session.scalar(select(Source).where(Source.citation_key == citation_key))
    if source is None:
        source = Source(
            citation_key=citation_key,
            source_type=SourceType.REFERENCE,
            title=seed["source_title"],
            claim_supported="No claim asserted; evidence review is pending.",
            evidence_review_status=ReviewStatus.UNREVIEWED,
            publication_status=PublicationStatus.DRAFT,
        )
        session.add(source)
        session.flush()
    return source


def seed_knowledge(session: Session) -> None:
    """Insert the conservative knowledge-v1 seed without publishing any record.

    The caller owns the transaction. Existing rows are found using stable codes,
    slugs, and citation keys, so calling this function repeatedly is safe.
    """
    symbols_by_slug: dict[str, Symbol] = {}
    for seed in _SYMBOL_SEEDS:
        tradition = _get_or_create_tradition(session, seed)
        source = _get_or_create_source(session, seed)
        symbol = session.scalar(
            select(Symbol).where(
                Symbol.tradition_id == tradition.id,
                Symbol.slug == seed["slug"],
            )
        )
        if symbol is None:
            symbol = Symbol(
                tradition_id=tradition.id,
                slug=seed["slug"],
                canonical_name=seed["canonical_name"],
                category=seed["category"],
                historical_context=seed["historical_context"],
                primary_source_meaning=seed["primary_source_meaning"],
                misuse_constraints=seed["misuse_constraints"],
                historical_name_status=seed["historical_name_status"],
                modern_name=seed.get("modern_name"),
                modern_interpretation=seed.get("modern_interpretation"),
                historical_evidence_review_status=ReviewStatus.UNREVIEWED,
                modern_interpretation_review_status=ReviewStatus.UNREVIEWED,
                publication_status=PublicationStatus.DRAFT,
            )
            session.add(symbol)
            session.flush()
        symbols_by_slug[seed["slug"]] = symbol
        association = session.scalar(
            select(SymbolSource).where(
                SymbolSource.symbol_id == symbol.id,
                SymbolSource.source_id == source.id,
            )
        )
        if association is None:
            session.add(
                SymbolSource(
                    symbol_id=symbol.id,
                    source_id=source.id,
                    relationship_type=seed["source_relationship"],
                    association_notes="Seed context only; evidence review remains pending.",
                )
            )
            session.flush()

    card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))
    if card is None:
        card = OracleCard(
            slug="the-mountain",
            name="The Mountain",
            subtitle="The Wisdom of Stillness",
            publication_status=PublicationStatus.DRAFT,
        )
        session.add(card)
        session.flush()

    gen = symbols_by_slug["gen"]
    association = session.scalar(
        select(CardSymbol).where(
            CardSymbol.card_id == card.id,
            CardSymbol.symbol_id == gen.id,
        )
    )
    if association is None:
        session.add(
            CardSymbol(
                card_id=card.id,
                symbol_id=gen.id,
                role=CardRole.PRIMARY,
                display_order=0,
            )
        )
        session.flush()
