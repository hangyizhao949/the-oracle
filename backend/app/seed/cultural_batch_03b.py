"""Draft import for Cultural Knowledge Batch 03A Tarot dossiers."""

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
from app.schemas.card_content import OracleCardInterpretationContent
from app.seed.knowledge import seed_knowledge


CULTURAL_BATCH_03B_VERSION = "cultural-batch-03b"


def _content(essence: str, light: str, shadow: str, guidance: str, question: str, core: list[str], secondary: list[str]) -> dict[str, object]:
    return OracleCardInterpretationContent(
        card_essence=essence,
        light=light,
        shadow=shadow,
        guidance=guidance,
        reflection_question=question,
        core_themes=core,
        secondary_themes=secondary,
        editorial_classification={
            "historical_layer": "Early Italian Tarot game history, later divinatory/occult interpretation, and RWS developments are kept distinct; card-specific evidence remains source-scoped.",
            "modern_editorial": "Card Essence, Light, Shadow, Guidance, Reflection Question, and themes are original modern THE ORACLE writing.",
            "provenance_boundary": "General museum chronology does not independently verify a card's early title, imagery, rules, or meaning.",
        },
    ).model_dump()


_SOURCES: dict[str, dict[str, object]] = {
    "vam-tarot-history": {
        "title": "A history of tarot cards",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://www.vam.ac.uk/articles/tarot-cards",
        "language_code": "en",
        "original_title": "A history of tarot cards",
        "translator_or_editor": "Victoria and Albert Museum editorial page",
        "claim_supported": "Broad chronology: fifteenth-century European Tarot as a card game; later fortune-telling and occult developments; RWS first printed 1909/1910. The page links individual V&A objects, including c.1490 Star and Death cards and the RWS Fool, but does not verify every card-level claim.",
        "notes": "Contextual museum history. Card-specific names, imagery, rules, and meanings are not promoted beyond the linked object evidence. Formal evidence review remains unreviewed.",
    },
    "morgan-visconti-pending": {
        "title": "Visconti–Sforza Tarot Cards collection",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://www.themorgan.org/collection/tarot-cards",
        "language_code": "en",
        "original_title": "Visconti–Sforza Tarot Cards",
        "translator_or_editor": "Morgan Library & Museum collection page",
        "claim_supported": "Identified museum collection lead for fifteenth-century Italian Tarot cards and variant titles; direct object-level verification was unavailable during this import pass.",
        "notes": "Pending contextual reference only. It does not independently verify any selected card's title, image, rules, or interpretation. Formal evidence review remains unreviewed.",
    },
}


_DOSSIERS: tuple[dict[str, object], ...] = (
    {"slug": "fool", "name": "The Fool", "canonical": "Il Matto / Le Mat", "historical": "A distinctive Italian trump/game card whose rank, ordering, and rules vary; later RWS Fool imagery is twentieth-century.", "meaning": "The early layer supports a special card in the game tradition, not a universal zero, hero's journey, or psychological archetype.", "misuse": "Do not back-project zero, hero's journey, Egyptian origins, or RWS meanings into fifteenth-century Tarot.", "content": _content("The Fool meets the unknown without pretending it can be controlled. This card invites a beginning shaped by curiosity and care: step toward what is opening, notice the ground beneath you, and let experience teach you what certainty cannot.", "Curiosity, openness, courage, play, willingness to learn.", "Impulsiveness, denial of consequences, naivety, escape from responsibility.", "Take the next honest step rather than demanding a complete map. Keep enough attention on practical consequences to stay safe, while leaving room for surprise, discovery, and a beginning that cannot yet explain itself.", "What would I try if I could remain open without abandoning discernment?", ["Openness", "Beginnings", "Uncertainty"], ["Curiosity", "Risk Awareness", "Learning Through Experience"])},
    {"slug": "magician", "name": "The Magician", "canonical": "Il Bagatto / Le Bateleur", "historical": "A low or opening trump figure in early Italian/French traditions; RWS table imagery is later.", "meaning": "A named figure in a changing trump/game sequence; Mercury, occult mastery, and manifestation are later correspondences.", "misuse": "Do not present universal occult mastery or Mercury correspondence as early Italian meaning.", "content": _content("The Magician gathers what is already within reach and makes one deliberate thing possible. This is not a promise of control; it is an invitation to notice your tools, name your intention, and begin with what you can honestly do now.", "Skill, initiative, clarity, resourcefulness, focused action.", "Performance without substance, manipulation, scattered effort, overconfidence.", "Inventory the skills, relationships, and practical resources available to you. Choose one clear action and let results, rather than self-presentation, show whether your method is working.", "What resource am I overlooking because I am waiting for a more impressive one?", ["Agency", "Craft", "Intention"], ["Communication", "Experiment", "Responsibility"])},
    {"slug": "high-priestess", "name": "The High Priestess", "canonical": "La Papessa / La Papesse", "historical": "A contested female religious or papal figure in early trumps; RWS priestess symbolism is later.", "meaning": "A female courtly/religious image whose historical referent is unsettled; Pope Joan and universal secret wisdom are not established facts.", "misuse": "Do not claim Pope Joan, divine-feminine doctrine, or occult priestess meaning as verified fifteenth-century history.", "content": _content("The High Priestess asks you to stay with what is not yet ready to be spoken. Her stillness is not a promise that hidden knowledge will arrive; it is a practice of listening carefully before a conclusion hardens.", "Discernment, privacy, listening, patience, contextual awareness.", "Secrecy, passivity, projection, withholding what needs to be named.", "Give incomplete information room to develop, but keep testing your assumptions against observable facts. Quiet attention can protect a decision; silence should not become an excuse to avoid a necessary conversation.", "What do I know, what do I suspect, and what still needs evidence?", ["Discernment", "Thresholds", "Listening"], ["Privacy", "Context", "Timing"])},
    {"slug": "empress", "name": "The Empress", "canonical": "L’Imperatrice", "historical": "An imperial/courtly female authority image in early trump sequences; RWS fertility imagery is later.", "meaning": "A courtly authority figure, not proof of a universal maternal or fertility doctrine.", "misuse": "Avoid maternal essentialism and unsupported classical or Venus identifications.", "content": _content("The Empress turns attention into care that can endure. She invites you to nourish what you are building without confusing abundance with excess, and to let embodied knowledge, beauty, and patience shape the work.", "Generosity, stewardship, creativity, warmth, sustained care.", "Overgiving, possessiveness, indulgence, making care conditional.", "Notice which responsibilities genuinely need tending and which are maintained from habit or fear. Support growth with practical limits so that care remains reciprocal rather than quietly consuming you.", "What am I cultivating, and what kind of care will let it mature?", ["Nurture", "Stewardship", "Creation"], ["Embodiment", "Beauty", "Reciprocity"])},
    {"slug": "lovers", "name": "The Lovers", "canonical": "Gli Amanti / L’Amoureux", "historical": "A lovers or social-choice scene whose details vary by deck; the RWS angel and explicit choice are later.", "meaning": "A variable couple or social-choice image; romance-only and soulmate readings are modern.", "misuse": "Do not present the RWS angel, romance-only meaning, or universal soulmate claim as early fact.", "content": _content("The Lovers asks what your choices reveal about the values you are willing to live with. Attraction matters, but so do consent, reciprocity, and the courage to let a real relationship be more complex than its first promise.", "Reciprocity, commitment, honesty, alignment, mutual choice.", "Projection, dependency, divided loyalties, pleasing at your own expense.", "Name the values that need to guide this decision before you negotiate its details. A meaningful yes should leave room for two whole people, not require either person to disappear.", "Which choice would make my values visible in the way I live, not only in what I say?", ["Choice", "Reciprocity", "Values"], ["Relationship", "Consent", "Integration"])},
    {"slug": "chariot", "name": "The Chariot", "canonical": "Il Carro / Le Chariot", "historical": "A chariot, procession, or triumphal civic image in the trump sequence; RWS willpower symbolism is later.", "meaning": "A chariot/triumph motif, not a universal doctrine of victory or self-mastery.", "misuse": "Do not reduce the card to militarized success, meritocracy, or RWS-specific animals.", "content": _content("The Chariot is movement with direction, not motion for its own sake. It asks you to coordinate competing pressures, choose a route you can defend, and keep steering when progress depends on sustained attention rather than dramatic force.", "Direction, discipline, momentum, coordination, purposeful travel.", "Overdrive, domination, haste, treating people as obstacles.", "Decide what destination is actually yours before measuring speed. Build a route that accounts for resistance and rest, then let steady coordination—not adrenaline—carry the work forward.", "Where am I moving quickly without becoming more directed?", ["Direction", "Momentum", "Coordination"], ["Travel", "Discipline", "Resilience"])},
    {"slug": "justice", "name": "Justice", "canonical": "La Giustizia / La Justice", "historical": "A civic or virtue figure, often with scales or sword; modern karma is later.", "meaning": "A personified justice image; early cards do not supply modern court advice or a universal karma system.", "misuse": "Do not present karma, legal advice, or guaranteed fairness as historical card meaning.", "content": _content("Justice asks you to let consequences, context, and responsibility occupy the same frame. Fairness is more than a verdict: it is the patient work of seeing what happened, who was affected, and what repair is possible.", "Accountability, proportion, clarity, fairness, repair.", "Self-righteousness, false neutrality, punishment without listening, scorekeeping.", "Separate what you know from what you assume, then identify the responsibility that is actually yours. A fair response may require boundaries, restitution, or a decision to stop arguing for permission.", "What would a proportionate and accountable response look like here?", ["Accountability", "Proportion", "Repair"], ["Evidence", "Boundaries", "Consequence"])},
    {"slug": "hermit", "name": "The Hermit", "canonical": "L’Eremita / L’Ermite", "historical": "A solitary elder, pilgrim, or ascetic figure whose exact identity varies; RWS lantern symbolism is later.", "meaning": "A solitary religious or ascetic image, not a universal doctrine of isolation or inner work.", "misuse": "Do not universalize asceticism or treat the RWS lantern as an early fixed symbol.", "content": _content("The Hermit protects the kind of attention that cannot survive constant interruption. His invitation is not to vanish from your life, but to step back long enough to hear your own reasoning and return with something useful.", "Solitude, patience, inquiry, perspective, careful counsel.", "Withdrawal, superiority, avoidance, confusing distance with wisdom.", "Choose a bounded period for reflection and decide what question it should serve. Seek counsel when needed, then return to relationship and responsibility instead of making privacy permanent.", "What kind of solitude would help me return more honestly?", ["Solitude", "Inquiry", "Perspective"], ["Counsel", "Patience", "Return"])},
    {"slug": "death", "name": "Death", "canonical": "La Morte / La Mort", "historical": "A skeletal or memento mori image in an allegorical trump sequence; V&A lists a c.1490 Italian Death card.", "meaning": "A mortality/death allegory; it does not predict death or guarantee positive transformation.", "misuse": "Never use Death as a literal prediction or as proof that every ending is beneficial.", "content": _content("Death asks for honesty about an ending that has already changed the shape of things. It does not promise that loss is secretly good; it offers a clear place to grieve, release what is finished, and make room for what follows.", "Honesty, release, mourning, transition, renewal without denial.", "Avoidance, forced positivity, clinging, treating grief as a problem to solve.", "Name what has ended before deciding what comes next. Let grief, practical closure, and necessary support have their proper time; change becomes possible when you stop arguing with the fact of the loss.", "What ending needs to be acknowledged before I can choose my next step?", ["Endings", "Grief", "Release"], ["Transition", "Mortality", "Renewal"])},
    {"slug": "star", "name": "The Star", "canonical": "La Stella / L’Étoile", "historical": "A celestial/star image; V&A lists an approximately 1490 Italian Star card. Later hope and astrology are not projected backward.", "meaning": "A star/celestial image in an allegorical sequence; not proof of predictive astrology or destiny.", "misuse": "Do not treat the card as predictive astrology or a guaranteed positive outcome.", "content": _content("The Star restores orientation without demanding certainty. It invites a small, honest form of hope: enough light to choose the next direction, enough humility to keep listening when the landscape changes.", "Hope, orientation, replenishment, perspective, trust.", "Idealization, waiting for rescue, spiritual bypassing, fragile optimism.", "Let hope become a practice rather than a forecast. Choose one action that reflects the future you value, while allowing present evidence to revise the story you are telling about it.", "What modest source of hope can guide my next practical action?", ["Hope", "Orientation", "Renewal"], ["Perspective", "Trust", "Replenishment"])},
    {"slug": "moon", "name": "The Moon", "canonical": "La Luna / La Lune", "historical": "A moon/night allegory whose animals and path vary; later subconscious and astrological readings are modern or occult layers.", "meaning": "A variable moon/night image, not a universal unconscious, prophecy, or hidden-monster doctrine.", "misuse": "Do not claim predictive astrology or a fixed subconscious meaning.", "content": _content("The Moon marks a landscape where perception is active but incomplete. It asks you to move carefully through uncertainty, respecting intuition without allowing fear, projection, or a compelling story to impersonate evidence.", "Imagination, sensitivity, ambiguity tolerance, symbolic awareness.", "Projection, confusion, anxiety, seductive misreading.", "Slow down conclusions and separate what you sensed from what you can verify. Use intuition as a question-generator, then seek daylight through conversation, records, and time.", "Which part of this story is evidence, and which part is my fear filling in the dark?", ["Ambiguity", "Perception", "Uncertainty"], ["Imagination", "Intuition", "Verification"])},
    {"slug": "world", "name": "The World", "canonical": "Il Mondo / Le Monde", "historical": "A worldly or cosmic completion motif in later standard sequences; universal journey language is later.", "meaning": "A world/cosmic image associated with the closing end of later standard sequences, not guaranteed spiritual completion.", "misuse": "Do not assert a universal journey, fixed elemental correspondences, or perfection as early historical fact.", "content": _content("The World asks you to recognize what has become whole enough to be shared, carried forward, or consciously released. Completion is not perfection; it is the ability to see the full shape of an experience and choose what belongs in the next chapter.", "Integration, perspective, belonging, completion, earned confidence.", "Perfectionism, premature closure, isolation inside achievement, fear of the next beginning.", "Gather the lessons, relationships, and unfinished edges of this cycle without pretending they are identical. Mark what is complete, tend what remains, and let the next beginning arise from a fuller view.", "What can I honor as complete without requiring it to have been perfect?", ["Integration", "Completion", "Perspective"], ["Belonging", "Transition", "Continuity"]),
    },
)


def _get_or_create_source(session: Session, key: str) -> Source:
    data = _SOURCES[key]
    citation_key = f"{CULTURAL_BATCH_03B_VERSION}:{key}"
    source = session.scalar(select(Source).where(Source.citation_key == citation_key))
    if source is None:
        source = Source(
            citation_key=citation_key,
            title=data["title"],
            source_type=data["source_type"],
            source_url=data["source_url"],
            language_code=data["language_code"],
            original_title=data["original_title"],
            translator_or_editor=data["translator_or_editor"],
            claim_supported=data["claim_supported"],
            notes=f"{CULTURAL_BATCH_03B_VERSION}\n{data['notes']}",
            evidence_review_status=ReviewStatus.UNREVIEWED,
            publication_status=PublicationStatus.DRAFT,
        )
        session.add(source)
        session.flush()
    elif source.publication_status is PublicationStatus.DRAFT and source.evidence_review_status is ReviewStatus.UNREVIEWED:
        source.claim_supported = data["claim_supported"]
        source.notes = f"{CULTURAL_BATCH_03B_VERSION}\n{data['notes']}"
        session.flush()
    return source


def _ensure_source_link(session: Session, symbol: Symbol, source: Source, relationship: SourceRelationshipType, scope: str) -> None:
    link = session.scalar(select(SymbolSource).where(SymbolSource.symbol_id == symbol.id, SymbolSource.source_id == source.id))
    notes = f"{CULTURAL_BATCH_03B_VERSION}; claim scope: {scope}; shared chronology does not verify card-specific claims; review remains unreviewed."
    if link is None:
        session.add(SymbolSource(symbol_id=symbol.id, source_id=source.id, relationship_type=relationship, association_notes=notes))
        session.flush()
    elif symbol.publication_status is PublicationStatus.DRAFT and symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED:
        link.relationship_type = relationship
        link.association_notes = notes
        session.flush()


def seed_cultural_batch_03b(session: Session) -> None:
    """Import Tarot Batch 03A as idempotent draft/unreviewed knowledge."""
    seed_knowledge(session)
    tradition = session.scalar(select(Tradition).where(Tradition.code == "tarot"))
    if tradition is None:
        tradition = Tradition(code="tarot", name="Tarot", description="Tarot card-game and later interpretive traditions; evidence review is pending.")
        session.add(tradition)
        session.flush()

    vam = _get_or_create_source(session, "vam-tarot-history")
    morgan = _get_or_create_source(session, "morgan-visconti-pending")
    for dossier in _DOSSIERS:
        content = dossier["content"]
        symbol = session.scalar(select(Symbol).where(Symbol.tradition_id == tradition.id, Symbol.slug == dossier["slug"]))
        if symbol is None:
            symbol = Symbol(
                tradition_id=tradition.id,
                slug=dossier["slug"],
                canonical_name=dossier["canonical"],
                category="tarot-major-arcana",
                historical_context=dossier["historical"],
                primary_source_meaning=dossier["meaning"],
                misuse_constraints=dossier["misuse"],
                historical_name_status=HistoricalNameType.UNCERTAIN,
                original_name=dossier["canonical"],
                original_language_code="it",
                translated_name=dossier["name"],
                translation_language_code="en",
                translation_notes="English Oracle title and regional variant; not a definitive historical translation.",
                modern_name=dossier["name"],
                modern_interpretation=content["card_essence"],
                relevant_themes=content["core_themes"] + content["secondary_themes"],
                historical_evidence_review_status=ReviewStatus.UNREVIEWED,
                modern_interpretation_review_status=ReviewStatus.UNREVIEWED,
                publication_status=PublicationStatus.DRAFT,
            )
            session.add(symbol)
            session.flush()
        elif symbol.publication_status is PublicationStatus.DRAFT and symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED:
            symbol.historical_context = dossier["historical"]
            symbol.primary_source_meaning = dossier["meaning"]
            symbol.misuse_constraints = dossier["misuse"]
            symbol.modern_interpretation = content["card_essence"]
            symbol.relevant_themes = content["core_themes"] + content["secondary_themes"]
            session.flush()

        card = session.scalar(select(OracleCard).where(OracleCard.slug == f"the-{dossier['slug']}"))
        if card is None:
            card = OracleCard(slug=f"the-{dossier['slug']}", name=dossier["name"], subtitle=dossier["canonical"], description="Draft Cultural Knowledge Batch 03A Tarot import; evidence and interpretation remain unreviewed.", interpretation_content=content, publication_status=PublicationStatus.DRAFT)
            session.add(card)
            session.flush()
        elif card.publication_status is PublicationStatus.DRAFT:
            card.interpretation_content = content
            session.flush()

        if session.scalar(select(CardSymbol).where(CardSymbol.card_id == card.id, CardSymbol.symbol_id == symbol.id)) is None:
            session.add(CardSymbol(card_id=card.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0))
            session.flush()

        _ensure_source_link(session, symbol, vam, SourceRelationshipType.CONTEXTUAL_REFERENCE, "museum chronology only; not direct verification of this card")
        _ensure_source_link(session, symbol, morgan, SourceRelationshipType.CONTEXTUAL_REFERENCE, "identified collection lead; direct object-level verification remains pending")


__all__ = ["CULTURAL_BATCH_03B_VERSION", "seed_cultural_batch_03b"]
