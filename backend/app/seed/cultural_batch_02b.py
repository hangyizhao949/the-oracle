"""Draft import for Cultural Knowledge Batch 02A Alchemy / Hermetic dossiers."""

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


CULTURAL_BATCH_02B_VERSION = "cultural-batch-02b"


def _content(
    essence: str,
    light: str,
    shadow: str,
    guidance: str,
    question: str,
    core: list[str],
    secondary: list[str],
) -> dict[str, object]:
    return OracleCardInterpretationContent(
        card_essence=essence,
        light=light,
        shadow=shadow,
        guidance=guidance,
        reflection_question=question,
        core_themes=core,
        secondary_themes=secondary,
        editorial_classification={
            "historical_layer": "Source-specific historical evidence; quotation and interpretation remain separately reviewed.",
            "modern_editorial": "Card Essence, Light, Shadow, Guidance, Reflection Question, and themes are original modern editorial work.",
            "provenance_boundary": "Greek Hermetic philosophy, alchemical laboratory traditions, and later interpretations are not interchangeable.",
        },
    ).model_dump()


_SOURCES: dict[str, dict[str, object]] = {
    "mirror-table-1597": {
        "title": "The Smaragdine Table of Hermes in The Mirror of Alchimy",
        "source_type": SourceType.PRIMARY,
        "source_url": "https://en.wikisource.org/wiki/The_Mirror_of_Alchimy/The_Smaragdine_Table_of_Hermes",
        "language_code": "en",
        "original_title": "The Smaragdine Table of Hermes, Trismegistus of Alchimy",
        "translator_or_editor": "1597 English witness; Wikisource transcription",
        "claim_supported": "Directly checked 1597 English wording for correspondence, generation, separation, ascent/descent, and the operation of the Sun; formal evidence review remains unreviewed.",
        "notes": "The witness uses early-modern spelling such as aboue, moone, seperate, and thinne. It is one English witness, not an original Arabic or Latin text; authorship and transmission remain unresolved.",
    },
    "mirror-alchimy-1597": {
        "title": "The Mirrour of Alchimy",
        "source_type": SourceType.PRIMARY,
        "source_url": "https://en.wikisource.org/wiki/The_Mirror_of_Alchimy/The_Mirrour_of_Alchimy",
        "language_code": "en",
        "original_title": "The Mirrour of Alchimy",
        "translator_or_editor": "1597 English witness; Wikisource transcription",
        "claim_supported": "Directly checked 1597 English passages on conioyning, vessels, furnaces, the stone, and color changes; formal evidence review remains unreviewed.",
        "notes": "The title-page attribution to Roger Bacon is not independently treated as settled authorship. The witness is source-specific and does not establish a universal alchemical system.",
    },
    "harvard-ch-i": {
        "title": "Corpus Hermeticum I",
        "source_type": SourceType.TRANSLATION,
        "source_url": "https://cswr.hds.harvard.edu/news/2026/02/13/corpus-hermeticum-i",
        "language_code": "en",
        "original_title": "Corpus Hermeticum I / Poimandres",
        "translator_or_editor": "Matthew Andrews; Greek source Nock–Festugière, vol. I (1945)",
        "claim_supported": "Section locators CH I §§1, 3–7, and selected terminology are traceable to the named Greek edition and Matthew Andrews translations; full evidence review remains unreviewed.",
        "notes": "Only short Greek terms/locators are stored; no lengthy copyrighted translation is reproduced. Copenhaver (1992) uses the same section numbering.",
    },
    "hermeticum-ch-i": {
        "title": "Poimandres section guide",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://thehermeticum.com/texts/corpus-hermeticum/poimandres/",
        "language_code": "en",
        "original_title": "Poimandres",
        "translator_or_editor": "The Hermeticum editorial guide",
        "claim_supported": "Provides accessible CH I section numbering and identifies §§24–26 as the ascent passage; it is a guide, not an independent Greek witness.",
        "notes": "Contextual reference only; exact Greek collation remains pending.",
    },
    "harvard-ch-xiii": {
        "title": "Corpus Hermeticum XIII",
        "source_type": SourceType.TRANSLATION,
        "source_url": "https://cswr.hds.harvard.edu/news/2026/07/07/corpus-hermeticum-xiii",
        "language_code": "en",
        "original_title": "Corpus Hermeticum XIII",
        "translator_or_editor": "Matthew Andrews; Greek source Nock–Festugière, vol. II",
        "claim_supported": "Short Greek excerpts and section locators for CH XIII §§3, 4, and 11, including ἐγεννήθην ἐν νῷ; formal evidence review remains unreviewed.",
        "notes": "Only short Greek terms and locators are stored; no lengthy copyrighted translation is reproduced.",
    },
    "hermeticum-ch-xiii": {
        "title": "Corpus Hermeticum XIII: On Rebirth",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://thehermeticum.com/texts/corpus-hermeticum/xiii-on-rebirth/",
        "language_code": "en",
        "original_title": "Corpus Hermeticum XIII",
        "translator_or_editor": "The Hermeticum editorial guide",
        "claim_supported": "Provides accessible section locators for CH XIII §§1–8, 11, and 15, following Nock–Festugière and Copenhaver numbering; it is not an independent Greek witness.",
        "notes": "Contextual reference only; exact full-passage collation remains pending.",
    },
    "theosis-corpus-hermeticum": {
        "title": "Corpus Hermeticum collection index",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://theosislibrary.com/collections/corpus-hermeticum",
        "language_code": "en",
        "original_title": "Corpus Hermeticum",
        "translator_or_editor": "Parthey (1854) Greek; G.R.S. Mead (1906) English, as identified by the index",
        "claim_supported": "Identifies public text resources and 22-section CH XIII structure; no independent quotation is asserted.",
        "notes": "Identified-but-unverified index reference; not promoted to reviewed evidence.",
    },
    "bphv-emerald-context": {
        "title": "Tabula smaragdina transmission note",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://www.bphv.eu/en/node/186",
        "language_code": "en",
        "original_title": "Tabula smaragdina",
        "translator_or_editor": "Bibliotheca Philosophica Virtualis catalogue",
        "claim_supported": "Provides reported Arabic/Latin transmission context for the Emerald Tablet; it is not an independently checked quotation witness.",
        "notes": "Catalogue context only; dating, attribution, and a lost Greek antecedent remain unresolved.",
    },
    "rosarium-pending": {
        "title": "Rosarium Philosophorum research copy",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://www.aboutpsyche.com/_media/books_and_literature/rosarium_philosophorum/rosarium_philosophorum.pdf",
        "language_code": "la",
        "original_title": "Rosarium Philosophorum",
        "translator_or_editor": "Research copy; exact witness metadata pending",
        "claim_supported": "Potential later emblem context for Conjunction only; no specific image, caption, or page was independently verified.",
        "notes": "Pending contextual reference; not used as verified quotation evidence.",
    },
}


_DOSSIERS: tuple[dict[str, object], ...] = (
    {"slug": "emerald-tablet", "name": "The Emerald Tablet", "canonical": "Tabula Smaragdina / al-Lawḥ al-zumurrudh", "category": "hermetic-alchemical-text", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "Tabula Smaragdina", "language": "la", "historical": "A compact text transmitted through Arabic and Latin Hermetic-alchemical materials; the checked 1597 English witness uses correspondence, generation, separation, ascent, descent, and the operation of the Sun.", "meaning": "The checked witness supports correspondence and transformation imagery without establishing one definitive translation or universal doctrine.", "misuse": "Do not call it an unchanged ancient Egyptian text, treat as-above-so-below as every witness's wording, or claim a universal law, recipe, or psychology.", "content": _content("The Emerald Tablet asks you to look for relationships without flattening differences. Meaning may travel between levels, languages, and forms, but every translation changes what it carries. Let correspondence sharpen your attention rather than replace the work of discernment.", "Integration, careful translation, pattern recognition, humility before complexity, and patience with layered meaning.", "Overgeneralization, borrowed certainty, forced equivalence, or treating a memorable slogan as permission to skip evidence.", "Notice the patterns connecting different parts of your life, but resist the urge to make everything mean the same thing. Look for what echoes across situations, and let the differences guide you toward a clearer understanding.", "What correspondence is illuminating my situation, and what difference must I refuse to erase?", ["Correspondence", "Transmission", "Transformation"], ["Translation", "Integration", "Discernment"]), "sources": [("mirror-table-1597", SourceRelationshipType.HISTORICAL_EVIDENCE), ("bphv-emerald-context", SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug": "poimandres", "name": "The Poimandres", "canonical": "Poimandres (Ποιμάνδρης), Corpus Hermeticum I", "category": "hermetic-text", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "Ποιμάνδρης", "language": "grc", "historical": "Greek Hermetic visionary dialogue involving Mind, cosmological generation, embodiment, and a text-specific ascent motif.", "meaning": "CH I supports a visionary account of cosmology and human knowing; it is not an ancient Egyptian scripture or one universal Hermetic creed.", "misuse": "Do not present it as Egyptian scripture, modern psychology, or a settled etymology for Poimandres.", "content": _content("The Poimandres opens a space where a vision changes the scale of the question. Let wonder widen your attention, while remembering that a powerful image still asks to be interpreted carefully.", "Curiosity, perspective, disciplined wonder, intellectual humility, and the courage to ask larger questions.", "Grandiosity, escapism, borrowed revelation, or mistaking a compelling vision for unquestionable proof.", "Let the larger pattern inform you without erasing the immediate world. Write down what the vision changes, then test its implications against evidence and lived responsibility.", "What becomes visible when I widen the frame without abandoning discernment?", ["Vision", "Inquiry", "Cosmological Perspective"], ["Responsibility", "Embodiment", "Humility"]), "sources": [("harvard-ch-i", SourceRelationshipType.TRANSLATION_EVIDENCE), ("hermeticum-ch-i", SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug": "nous", "name": "The Nous", "canonical": "νοῦς in Corpus Hermeticum I", "category": "hermetic-concept", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "νοῦς", "language": "grc", "historical": "Greek Hermetic mind/intellect vocabulary located in CH I §§1 and 6–7; the checked Greek form is ἐν τῷ νοΐ μου.", "meaning": "The passage concerns mind or intellect in relation to divine and human knowing; translation range depends on context.", "misuse": "Do not equate nous with a modern higher self, brain science, or a universal soul taxonomy.", "content": _content("The Nous asks what kind of attention can meet a difficult truth. Intelligence here is not speed or certainty; it is the patient work of distinguishing what you know, what you infer, and what you still need to learn.", "Discernment, attention, clarity, intellectual humility, and careful distinction.", "Overthinking, abstraction, superiority, or confusing analysis with understanding.", "Separate observation from interpretation. Give your mind enough quiet to notice its assumptions, then choose the next question that genuinely improves your understanding.", "What am I treating as knowledge when it is still an interpretation?", ["Mind", "Discernment", "Knowing"], ["Attention", "Humility", "Interpretation"]), "sources": [("harvard-ch-i", SourceRelationshipType.TRANSLATION_EVIDENCE)]},
    {"slug": "celestial-passage", "name": "The Celestial Passage", "canonical": "Ascent passage, Corpus Hermeticum I §§24–26", "category": "hermetic-cosmology", "name_status": HistoricalNameType.UNCERTAIN, "original_name": "CH I §§24–26", "language": "grc", "historical": "A text-specific CH I ascent through seven zones toward the Ogdoad; the guide notes that planetary is interpretive because §25 counts zones without naming planets.", "meaning": "The passage supports a specific cosmological movement, not a universal planetary ladder or modern ascension doctrine.", "misuse": "Do not universalize seven spheres, treat planetary imagery as science, or present ascension as a timeless spiritual rule.", "content": _content("The Celestial Passage marks a change in perspective rather than an escape from ordinary life. Move through the questions one layer at a time, carrying what you have learned without pretending that every horizon is the same.", "Perspective, release, reorientation, patience, and the ability to hold a wider horizon.", "Spiritual bypassing, detachment, superiority, or chasing transcendence to avoid ordinary obligations.", "Let each change of perspective answer a real question. Do not rush toward the highest view; notice what the next layer asks you to relinquish and what it asks you to carry.", "What perspective am I ready to enter, and what responsibility must travel with me?", ["Passage", "Perspective", "Reorientation"], ["Release", "Sequence", "Responsibility"]), "sources": [("hermeticum-ch-i", SourceRelationshipType.CONTEXTUAL_REFERENCE), ("harvard-ch-i", SourceRelationshipType.TRANSLATION_EVIDENCE)]},
    {"slug": "regeneration", "name": "The Regeneration", "canonical": "Palingenesia, Corpus Hermeticum XIII", "category": "hermetic-discourse", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "παλιγγενεσία", "language": "grc", "historical": "CH XIII §§1–8, 11, and 15 is a Greek dialogue about rebirth/regeneration, mind, powers, torments, and a reference back to Poimandres.", "meaning": "Regeneration is a translation choice for a text-specific discourse; it does not prove reincarnation or modern therapy.", "misuse": "Do not present palingenesia as a universal psychological stage, reincarnation promise, or therapeutic prescription.", "content": _content("Regeneration is not a demand to become someone else overnight. It is the patient recognition that an old pattern has finished teaching what it can, and that a new form needs practice before it can feel natural.", "Renewal, re-patterning, ethical change, patience, and a willingness to practice differently.", "Self-erasure, perfectionism, spiritual exceptionalism, or promising transformation without sustained change.", "Choose one repeated pattern to examine honestly. Make the smallest change you can keep, and let evidence of practice—not intensity of feeling—show whether regeneration is occurring.", "What pattern is ready to change, and what practice would make that change real?", ["Regeneration", "Renewal", "Practice"], ["Ethical Change", "Embodiment", "Patience"]), "sources": [("hermeticum-ch-xiii", SourceRelationshipType.CONTEXTUAL_REFERENCE), ("harvard-ch-xiii", SourceRelationshipType.TRANSLATION_EVIDENCE), ("theosis-corpus-hermeticum", SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug": "vessel", "name": "The Vessel", "canonical": "Vessel and furnace, The Mirrour of Alchimy chapter V", "category": "alchemical-apparatus", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "vessell", "language": "en", "historical": "The 1597 English witness describes a round, narrow-necked, sealed vessel of glass or earth as part of a material process.", "meaning": "Containment, closure, and heat are practical conditions in this witness, not a timeless psychological archetype.", "misuse": "Do not claim every alchemical tradition used one vessel or turn laboratory equipment into universal inner symbolism.", "content": _content("The Vessel asks what a process needs in order to remain intact. Boundaries are not always barriers; sometimes they are the conditions that let fragile work develop without being scattered too soon.", "Containment, patience, protection, structure, and respect for a process's conditions.", "Secrecy, isolation, overcontrol, or confusing protection with refusal to change.", "Define the boundary that protects the work, then check whether it still serves its purpose. A good container supports transformation without claiming ownership over what is growing inside it.", "What boundary would protect this process without turning it into a prison?", ["Containment", "Vessel", "Conditions"], ["Protection", "Patience", "Permeability"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE)]},
    {"slug": "athanor", "name": "The Athanor", "canonical": "Continuously heated furnace concept; term not attested in checked 1597 witness", "category": "alchemical-apparatus", "name_status": HistoricalNameType.UNCERTAIN, "original_name": "furnace (term athanor pending)", "language": "en", "historical": "The 1597 witness describes a continuously heated, enclosed furnace but does not use the lexical term athanor.", "meaning": "Regulated heat is source-specific laboratory description; the title Athanor is an editorial label pending lexical corroboration.", "misuse": "Do not claim the checked witness attests athanor or project one standardized furnace onto all alchemical laboratories.", "content": _content("The Athanor is a reminder that steadiness is an active discipline. A workable heat is neither dramatic nor absent; it is calibrated, sustained, and adjusted when the material gives new information.", "Consistency, calibration, endurance, attentiveness, and measured effort.", "Stagnation, compulsive control, burnout, or treating endurance as proof of virtue.", "Find the pace that keeps the work alive. Monitor the conditions, make small adjustments, and resist both the flare of urgency and the false comfort of doing nothing.", "What steady condition would let this work continue without consuming me?", ["Regulated Heat", "Continuity", "Calibration"], ["Endurance", "Adjustment", "Attention"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE)]},
    {"slug": "philosophers-stone", "name": "The Philosopher's Stone", "canonical": "Stone / red and white elixir language", "category": "alchemical-substance", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "stone / elixir", "language": "en", "historical": "The 1597 witness describes a stone, red and white elixirs, and projection onto imperfect bodies; other texts vary.", "meaning": "The stone is part of one technical and philosophical account of preparation and perfection, not one stable object across all alchemy.", "misuse": "Do not claim literal transmutation, immortality, a universal recipe, or one historical meaning for lapis philosophorum.", "content": _content("The Philosopher's Stone is less a promise of instant perfection than a question about what you are refining, and why. Value emerges through repeated work, not through the glamour of a final object.", "Refinement, purpose, patience, discernment, and responsible ambition.", "Greed, perfectionism, magical thinking, or sacrificing the present for an imagined final state.", "Name the quality you are trying to cultivate and the work it actually requires. Let the process test the aspiration; do not let a shining goal excuse harmful methods.", "What am I refining, and what would responsible success look like along the way?", ["Refinement", "Value", "Purpose"], ["Patience", "Method", "Responsibility"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE)]},
    {"slug": "nigredo", "name": "The Nigredo", "canonical": "Blackening / putrefaction image", "category": "alchemical-operation", "name_status": HistoricalNameType.UNCERTAIN, "original_name": "blackening; nigredo terminology pending", "language": "en", "historical": "The 1597 witness calls the first operation putrefaction and says the stone is made black; it does not establish a universal stage system.", "meaning": "Blackening is attested in this source-specific operation, not as a fixed first stage or Jungian shadow.", "misuse": "Never present a universal nigredo–albedo–rubedo sequence or modern shadow work as ancient fact.", "content": _content("The Nigredo names the uncomfortable work of seeing what has broken down. It does not promise that darkness is good; it asks whether honest attention can turn disintegration into information without romanticizing pain.", "Honesty, decomposition of assumptions, patience, realism, and room for necessary endings.", "Despair, fixation on damage, romanticizing suffering, or treating darkness as a badge of depth.", "Describe what is actually dissolving before assigning it a grand meaning. Keep support close, reduce avoidable harm, and let the next form emerge only after the evidence is clear.", "What is ending in plain terms, before I turn it into a story?", ["Blackening", "Decomposition", "Honest Endings"], ["Realism", "Release", "Discernment"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE)]},
    {"slug": "albedo", "name": "The Albedo", "canonical": "Whitening / true whiteness image", "category": "alchemical-operation", "name_status": HistoricalNameType.UNCERTAIN, "original_name": "true whiteness; albedo terminology pending", "language": "en", "historical": "The 1597 witness describes true whiteness and says red is hidden in whiteness; sequence and meaning vary across sources.", "meaning": "Whitening is a source-specific color phase, not a universal second stage or moral purity claim.", "misuse": "Do not make albedo a universal stage or equate whiteness with moral purity or psychological cleansing.", "content": _content("The Albedo offers a moment when what was obscured becomes easier to see. Clarity is not the same as certainty; it is the responsibility to notice what has changed and revise your understanding accordingly.", "Clarification, visibility, discernment, revision, and a cleaner view of what remains.", "Sterility, moral purity fantasies, overconfidence, or erasing complexity in the name of clarity.", "Separate what is newly visible from what is merely comforting. Revise the map, keep the unanswered questions, and let clarity make your next action more precise.", "What has become clearer, and what uncertainty still deserves protection?", ["Whitening", "Clarification", "Visibility"], ["Revision", "Discernment", "Complexity"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE)]},
    {"slug": "rubedo", "name": "The Rubedo", "canonical": "Reddening / red crown image", "category": "alchemical-operation", "name_status": HistoricalNameType.UNCERTAIN, "original_name": "redness; rubedo terminology pending", "language": "en", "historical": "The 1597 witness describes becoming all red and a red crown; it does not establish a universal endpoint.", "meaning": "Reddening is a source-specific later operation and image of completion, not a guaranteed final stage.", "misuse": "Do not make rubedo a universal last stage, success state, or coded psychological endpoint.", "content": _content("The Rubedo asks what it means to bring an insight into embodied action. Completion is not a dramatic finish line; it is the point where a chosen value can survive contact with time, consequence, and the ordinary world.", "Embodiment, commitment, vitality, responsibility, and completion that can be lived.", "Performance, conquest, premature closure, or treating intensity as evidence of truth.", "Give the work a form that can be sustained. Test the commitment in ordinary conditions, and let consequences—not spectacle—show whether completion has actually arrived.", "What would this insight look like if I had to live it consistently?", ["Reddening", "Embodiment", "Completion"], ["Commitment", "Vitality", "Consequence"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE)]},
    {"slug": "conjunction", "name": "The Conjunction", "canonical": "Conioyning / coniunctio", "category": "alchemical-operation", "name_status": HistoricalNameType.HISTORICALLY_ATTESTED, "original_name": "conioyning", "language": "en", "historical": "The 1597 witness defines alchemy with ‘naturally conioyning things more precious’; Rosarium imagery is identified but not independently verified.", "meaning": "Conjoining is a source-specific material transformation claim and does not require romantic, gendered, or Jungian union.", "misuse": "Do not back-project Jungian integration, romance, or fixed masculine/feminine oppositions into every use of coniunctio.", "content": _content("The Conjunction is the work of joining without pretending that the joined parts were ever identical. A real synthesis changes both sides, and it must be tested by what the new relation can actually sustain.", "Reciprocity, synthesis, negotiation, mutual change, and respect for difference.", "Fusion, coercion, dependency, false equivalence, or erasing difference to preserve harmony.", "Name what each side brings and what each side risks. Build the connection slowly enough for consent, friction, and unequal power to remain visible.", "What must remain distinct for this union to be honest?", ["Conjoining", "Synthesis", "Reciprocity"], ["Difference", "Negotiation", "Mutual Change"]), "sources": [("mirror-alchimy-1597", SourceRelationshipType.HISTORICAL_EVIDENCE), ("rosarium-pending", SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
)


def _get_or_create_source(session: Session, key: str) -> Source:
    data = _SOURCES[key]
    citation_key = f"{CULTURAL_BATCH_02B_VERSION}:{key}"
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
            notes=f"{CULTURAL_BATCH_02B_VERSION}\n{data['notes']}\nFormal source evidence review remains unreviewed.",
            evidence_review_status=ReviewStatus.UNREVIEWED,
            publication_status=PublicationStatus.DRAFT,
        )
        session.add(source)
        session.flush()
    elif source.publication_status is PublicationStatus.DRAFT and source.evidence_review_status is ReviewStatus.UNREVIEWED:
        source.claim_supported = data["claim_supported"]
        source.notes = f"{CULTURAL_BATCH_02B_VERSION}\n{data['notes']}\nFormal source evidence review remains unreviewed."
        session.flush()
    return source


def _ensure_source_link(
    session: Session,
    symbol: Symbol,
    source: Source,
    relationship: SourceRelationshipType,
    claim_scope: str,
) -> None:
    link = session.scalar(select(SymbolSource).where(SymbolSource.symbol_id == symbol.id, SymbolSource.source_id == source.id))
    if link is None:
        session.add(SymbolSource(symbol_id=symbol.id, source_id=source.id, relationship_type=relationship, association_notes=f"{CULTURAL_BATCH_02B_VERSION}; claim scope: {claim_scope}; source reuse does not verify unrelated claims; review remains unreviewed."))
        session.flush()
    elif symbol.publication_status is PublicationStatus.DRAFT and symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED:
        link.association_notes = f"{CULTURAL_BATCH_02B_VERSION}; claim scope: {claim_scope}; source reuse does not verify unrelated claims; review remains unreviewed."
        session.flush()


def _ensure_card_symbol(session: Session, card: OracleCard, symbol: Symbol) -> None:
    link = session.scalar(select(CardSymbol).where(CardSymbol.card_id == card.id, CardSymbol.symbol_id == symbol.id))
    if link is None:
        session.add(CardSymbol(card_id=card.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0))
        session.flush()


def seed_cultural_batch_02b(session: Session) -> None:
    """Import Batch 02A as idempotent draft/unreviewed knowledge."""
    seed_knowledge(session)
    tradition = session.scalar(select(Tradition).where(Tradition.code == "alchemy-hermetic"))
    if tradition is None:
        raise ValueError("Batch 02B requires the existing alchemy-hermetic tradition")

    for dossier in _DOSSIERS:
        content = dossier["content"]
        symbol = session.scalar(select(Symbol).where(Symbol.tradition_id == tradition.id, Symbol.slug == dossier["slug"]))
        if symbol is None:
            symbol = Symbol(
                tradition_id=tradition.id,
                slug=dossier["slug"],
                canonical_name=dossier["canonical"],
                category=dossier["category"],
                historical_context=dossier["historical"],
                primary_source_meaning=dossier["meaning"],
                misuse_constraints=dossier["misuse"],
                historical_name_status=dossier["name_status"],
                original_name=dossier["original_name"],
                original_language_code=dossier["language"],
                translated_name=dossier["name"],
                translation_language_code="en",
                translation_notes="Original THE ORACLE title; not a definitive translation. See source-specific limitations.",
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
            card = OracleCard(slug=f"the-{dossier['slug']}", name=dossier["name"], subtitle=dossier["canonical"], description="Draft Cultural Knowledge Batch 02A import; evidence and interpretation remain unreviewed.", interpretation_content=content, publication_status=PublicationStatus.DRAFT)
            session.add(card)
            session.flush()
        elif card.publication_status is PublicationStatus.DRAFT:
            card.interpretation_content = content
            session.flush()

        _ensure_card_symbol(session, card, symbol)
        for source_key, relationship in dossier["sources"]:
            _ensure_source_link(session, symbol, _get_or_create_source(session, source_key), relationship, dossier["meaning"])


__all__ = ["CULTURAL_BATCH_02B_VERSION", "seed_cultural_batch_02b"]
