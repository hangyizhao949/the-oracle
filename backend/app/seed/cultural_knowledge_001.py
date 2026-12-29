"""Draft Cultural Knowledge Development 001 content for The Mountain."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import PublicationStatus, ReviewStatus, SourceRelationshipType, SourceType
from app.models.oracle_card import OracleCard
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.models.tradition import Tradition
from app.schemas.card_content import OracleCardInterpretationContent
from app.seed.knowledge import seed_knowledge


CULTURAL_KNOWLEDGE_VERSION = "cultural-knowledge-001"
CULTURAL_REVIEW_VERSION = "cultural-review-001-v1.0"

ZHOUYI_ZHENGYI_URL = "https://zh.wikisource.org/wiki/周易正義/05艮"
ZHOUYI_JIJIE_URL = "https://zh.wikisource.org/wiki/周易集解_(李鼎祚)/卷十"
ZHOUYI_KONGYI_JISHUO_URL = "https://ctext.org/wiki.pl?chapter=694369&if=en"

HISTORICAL_QUOTATIONS = (
    {
        "key": "zhouyi-gen-52",
        "title": "Zhouyi, Hexagram 52",
        "quotation": "艮其背，不獲其身；行其庭，不見其人。无咎。",
        "source_url": ZHOUYI_ZHENGYI_URL,
        "claim_supported": "The supplied Hexagram 52 line text matches the checked Zhouyi Zhengyi page after normalizing simplified 无 to traditional 無; formal evidence review remains unreviewed.",
        "verification_note": "Exact wording is visible in the Gen section. The checked page renders 無咎, while the supplied brief uses simplified 无咎; no edition, date, translation, or historical attribution is asserted.",
    },
    {
        "key": "zhouyi-gen-52-tuan",
        "title": "Tuan Commentary on Hexagram 52",
        "quotation": "時止則止，時行則行，動靜不失其時，其道光明。",
        "source_url": ZHOUYI_ZHENGYI_URL,
        "claim_supported": "The supplied Tuan Commentary line text matches the checked Zhouyi Zhengyi page; formal evidence review remains unreviewed.",
        "verification_note": "Exact wording and punctuation match the checked page's 彖 section. Zhouyi Jijie also displays the wording in its Gen section; the ctext reference was inaccessible (HTTP 403) during review.",
    },
    {
        "key": "zhouyi-gen-52-xiang",
        "title": "Xiang Commentary on Hexagram 52",
        "quotation": "兼山，艮；君子以思不出其位。",
        "source_url": ZHOUYI_ZHENGYI_URL,
        "claim_supported": "The supplied Xiang Commentary line text matches the checked Zhouyi Zhengyi page after punctuation normalization; formal evidence review remains unreviewed.",
        "verification_note": "The checked page renders 兼山，艮，君子以思，不出其位。 with commas where the supplied brief uses a semicolon and omits the comma after 思. Zhouyi Jijie renders 兼山艮。君子以思不出其位。; the ctext reference was inaccessible (HTTP 403).",
    },
)

CARD_INTERPRETATION_CONTENT = OracleCardInterpretationContent(
    card_essence=(
        "Not every moment asks you to move forward. The Mountain invites you to recognize the "
        "wisdom of stillness, but also the importance of timing. To pause is not necessarily "
        "to surrender, just as moving forward is not always progress. True steadiness comes "
        "from knowing when to remain, when to release, and when to begin again."
    ),
    light="Patience, composure, discernment, restraint, and thoughtful action.",
    shadow="Rigidity, avoidance, emotional withdrawal, or remaining still long after the moment has changed.",
    guidance="Consider what deserves your attention now and what can wait. Make space for stillness without turning it into permanent hesitation. When the moment calls for action, allow yourself to move.",
    reflection_question="What in my life calls for stillness, and what is ready for movement?",
    core_themes=["Stillness", "Timing", "Boundaries"],
    secondary_themes=["Restraint", "Composure", "Appropriate Action"],
    editorial_classification={
        "stillness_and_appropriate_timing": "Supported by traditional textual interpretation.",
        "proper_place_and_limits": "Supported by traditional commentary.",
        "personal_boundaries_and_psychological_self_care": "Modern symbolic extension.",
        "light": "Original modern editorial interpretation, not a historical quotation.",
        "shadow": "Original modern editorial interpretation, not a historical quotation.",
        "guidance": "Original modern editorial interpretation, not a historical quotation.",
        "reflection_question": "Original modern editorial interpretation, not a historical quotation.",
    },
)


def _require_draft_unreviewed(symbol: Symbol, card: OracleCard) -> None:
    if symbol.publication_status is not PublicationStatus.DRAFT or card.publication_status is not PublicationStatus.DRAFT:
        raise ValueError("Cultural Knowledge 001 only updates draft records")
    if symbol.historical_evidence_review_status is not ReviewStatus.UNREVIEWED:
        raise ValueError("Gen historical evidence has already left the unreviewed state")
    if symbol.modern_interpretation_review_status is not ReviewStatus.UNREVIEWED:
        raise ValueError("Gen modern interpretation has already left the unreviewed state")


def _get_source(session: Session, quotation: dict[str, str]) -> Source:
    citation_key = f"{CULTURAL_KNOWLEDGE_VERSION}:{quotation['key']}"
    source = session.scalar(select(Source).where(Source.citation_key == citation_key))
    if source is None:
        source = Source(
            citation_key=citation_key,
            source_type=SourceType.PRIMARY,
            title=quotation["title"],
            claim_supported=quotation["claim_supported"],
            source_url=quotation["source_url"],
            notes=(
                f"{CULTURAL_REVIEW_VERSION}\n"
                f"Checked quotation: {quotation['quotation']}\n"
                f"Verification note: {quotation['verification_note']}\n"
                "Formal source evidence review remains unreviewed."
            ),
            evidence_review_status=ReviewStatus.UNREVIEWED,
            publication_status=PublicationStatus.DRAFT,
        )
        session.add(source)
        session.flush()
    else:
        if source.publication_status is not PublicationStatus.DRAFT or source.evidence_review_status is not ReviewStatus.UNREVIEWED:
            raise ValueError("Cultural Review 001 only updates draft, unreviewed sources")
        source.claim_supported = quotation["claim_supported"]
        source.source_url = quotation["source_url"]
        source.notes = (
            f"{CULTURAL_REVIEW_VERSION}\n"
            f"Checked quotation: {quotation['quotation']}\n"
            f"Verification note: {quotation['verification_note']}\n"
            "Formal source evidence review remains unreviewed."
        )
        session.flush()
    return source


def seed_cultural_knowledge_001(session: Session) -> None:
    """Add idempotent, unpublished Cultural Knowledge 001 content."""
    seed_knowledge(session)

    tradition = session.scalar(select(Tradition).where(Tradition.code == "iching"))
    symbol = session.scalar(
        select(Symbol).where(Symbol.tradition_id == tradition.id, Symbol.slug == "gen")
    ) if tradition is not None else None
    card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))
    if tradition is None or symbol is None or card is None:
        raise ValueError("Cultural Knowledge 001 requires the existing iching, gen, and the-mountain records")
    _require_draft_unreviewed(symbol, card)

    symbol.historical_context = (
        "Draft evidence record for Gen (艮), associated with I Ching Hexagram 52. "
        "The supplied quotations have checked textual matches with documented character and punctuation variants; formal historical evidence review remains unreviewed."
    )
    symbol.primary_source_meaning = (
        "No translation or historical interpretation is asserted; formal evidence review remains unreviewed."
    )
    symbol.modern_interpretation = CARD_INTERPRETATION_CONTENT.card_essence
    symbol.relevant_themes = CARD_INTERPRETATION_CONTENT.core_themes + CARD_INTERPRETATION_CONTENT.secondary_themes
    card.interpretation_content = CARD_INTERPRETATION_CONTENT.model_dump()

    for quotation in HISTORICAL_QUOTATIONS:
        source = _get_source(session, quotation)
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
                    relationship_type=SourceRelationshipType.HISTORICAL_EVIDENCE,
                    association_notes=f"{CULTURAL_REVIEW_VERSION}; textual match documented, formal evidence review remains unreviewed.",
                )
            )
            session.flush()
