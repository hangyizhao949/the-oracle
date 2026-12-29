"""Draft import for Cultural Knowledge Batch 04A Nordic Runes / Mythology."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import CardRole, HistoricalNameType, PublicationStatus, ReviewStatus, SourceRelationshipType, SourceType
from app.models.oracle_card import CardSymbol, OracleCard
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.models.tradition import Tradition
from app.schemas.card_content import OracleCardInterpretationContent
from app.seed.knowledge import seed_knowledge

CULTURAL_BATCH_04B_VERSION = "cultural-batch-04b"


def _content(essence: str, light: str, shadow: str, guidance: str, question: str, core: list[str], secondary: list[str]) -> dict[str, object]:
    return OracleCardInterpretationContent(
        card_essence=essence, light=light, shadow=shadow, guidance=guidance,
        reflection_question=question, core_themes=core, secondary_themes=secondary,
        editorial_classification={
            "historical_layer": "Runic alphabets, separate rune-poem traditions, medieval Norse literature, and modern divination remain distinct.",
            "modern_editorial": "All card fields and themes are original modern THE ORACLE writing.",
            "provenance_boundary": "Contextual sources do not verify unrelated card-specific titles, imagery, rules, or meanings.",
        },
    ).model_dump()


_SOURCES: dict[str, dict[str, object]] = {
    "bl-otho-bx": {
        "title": "Cotton MS Otho B X catalogue record",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://searcharchives.bl.uk/catalog/040-001102864",
        "language_code": "en", "original_title": "Cotton MS Otho B X",
        "translator_or_editor": "British Library Archives and Manuscripts Catalogue",
        "claim_supported": "Manuscript history for the lost Cotton MS Otho B X and its Old English Rune Poem; catalogue also records Hickes's 1705 facsimile basis. It does not directly verify a surviving poem leaf or every stanza translation.",
        "notes": "Contextual manuscript catalogue; poem leaf was destroyed in the 1731 fire. Evidence review remains unreviewed.",
    },
    "havamal-openbook": {
        "title": "Hávamál: The Words of the High One",
        "source_type": SourceType.TRANSLATION,
        "source_url": "https://books.openbookpublishers.com/10.11647/obp.0308.02.pdf",
        "language_code": "en", "original_title": "Hávamál",
        "translator_or_editor": "Open Book Publishers edition; named modern translator in edition",
        "claim_supported": "Independently checked Old Norse and English passage evidence for Hávamál stanzas 138–145, including the Rune-Winning quotations and locators; alternate numbering and translation choices remain possible.",
        "notes": "The only Batch 04A source promoted to independently checked quotation evidence. No extrapolation to unrelated cards. Evidence review remains unreviewed.",
    },
    "icelandic-rune-poem": {
        "title": "The Icelandic Rune Poem source dossier",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://hrafn-wikinger.com/en/runes/icelandic-rune-poem/",
        "language_code": "en", "original_title": "Icelandic Rune Poem",
        "translator_or_editor": "Hrafn source dossier; Lindroth 1913 / Kålund and Wimmer witnesses identified",
        "claim_supported": "Contextual manuscript and edition trail for the Younger Futhark Icelandic Rune Poem, including AM 687d, AM 461, Lindroth 1913, and variant limitations; not direct verification of every English rendering.",
        "notes": "Pending contextual reference. It explicitly warns against treating the poem as Elder Futhark evidence. Evidence review remains unreviewed.",
    },
    "sigrdrifumal-openbook": {
        "title": "Sigrdrífumál",
        "source_type": SourceType.TRANSLATION,
        "source_url": "https://books.openbookpublishers.com/10.11647/obp.0308.19.pdf",
        "language_code": "en", "original_title": "Sigrdrífumál",
        "translator_or_editor": "Open Book Publishers edition",
        "claim_supported": "Source-specific rune instruction and counsel sequence for The Counsel; exact stanza collation and translation attribution remain pending in Batch 04A, so no quotation is promoted as independently checked.",
        "notes": "Pending edition-level contextual reference; does not support an oath-centered title or historical efficacy claim. Evidence review remains unreviewed.",
    },
    "poetic-edda-pending": {
        "title": "Poetic Edda and Prose Edda contextual references",
        "source_type": SourceType.REFERENCE,
        "source_url": "https://books.openbookpublishers.com/10.11647/obp.0308.02.pdf",
        "language_code": "en", "original_title": "Poetic Edda / Prose Edda",
        "translator_or_editor": "Open Book Publishers source trail",
        "claim_supported": "Contextual source lead for Yggdrasill, Völuspá, Grímnismál, Þórr, and Huginn/Muninn; direct stanza/chapter collation remains pending for those dossiers.",
        "notes": "Pending contextual reference only. It does not directly verify every mythological card claim. Evidence review remains unreviewed.",
    },
}


_DOSSIERS: tuple[dict[str, object], ...] = (
    {"slug":"wealth","name":"The Wealth","canonical":"Feoh","historical":"Old English Feoh in the Old English Rune Poem, England, transmitted through lost Cotton MS Otho B X and Hickes 1705.","meaning":"The poem presents wealth as a social force with circulation and conflict; it is not a prosperity talisman or Elder Futhark divination meaning.","misuse":"Do not equate Old English Feoh with reconstructed Fehu or modern prosperity magic.","content":_content("Wealth is more than possession. The Wealth asks what resources are moving through your life, who is helped or harmed by that movement, and how security can become stewardship rather than a reason to close your hands.","Stewardship, circulation, generosity, security, practical value.","Hoarding, envy, extraction, status anxiety, confusing price with worth.","Trace where your resources come from and where they go next. Choose a form of security that does not depend on someone else remaining without options.","What kind of wealth would make my life more responsible, not merely more comfortable?",["Stewardship","Circulation","Value"],["Security","Generosity","Reciprocity"]),"sources":[("bl-otho-bx",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"thorn","name":"The Thorn","canonical":"Þorn","historical":"Old English Þorn in the Old English Rune Poem, England, through the Cotton Otho B X / Hickes 1705 transmission.","meaning":"The poem uses a sharp thorn and painful/dangerous imagery; it does not establish Thurisaz divination or a Thor association.","misuse":"Do not present Þorn as modern Thurisaz divination or Thor's rune.","content":_content("The Thorn marks the edge where contact becomes consequence. It invites you to protect what is tender, speak plainly about harm, and remember that a boundary can be an instrument of care rather than a weapon.","Boundaries, consequence, courage, protection, honest clarity.","Defensiveness, retaliation, suspicion, cruelty disguised as strength.","Identify the point at which continued contact stops being constructive. State the limit without theatrical punishment, then make the practical change that lets the boundary hold.","Which boundary would protect life here without becoming an excuse to wound?",["Boundaries","Consequence","Protection"],["Courage","Clarity","Discernment"]),"sources":[("bl-otho-bx",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"ice","name":"The Ice","canonical":"Íss","historical":"Old Icelandic Íss in the Icelandic Rune Poem, transmitted in sixteenth-century AM 687d and AM 461; Younger Futhark scope.","meaning":"The stanza's material images concern cold, crust, and slippery danger; it does not establish modern Isa blockage or emotional psychology.","misuse":"Do not treat the Icelandic poem as Elder Futhark doctrine or a fixed Isa divination meaning.","content":_content("The Ice asks you to respect a surface that can look stable while remaining dangerous. Pause long enough to read the conditions, then choose movement that is careful rather than frozen by fear.","Restraint, clarity, patience, caution, measured movement.","Stagnation, emotional numbness, brittleness, refusing necessary change.","Treat hesitation as information, not a verdict. Check the surface, ask what support is available, and move only when the conditions—not your impatience—make movement responsible.","What appears solid, and what evidence would tell me whether it can bear my weight?",["Pause","Conditions","Clarity"],["Restraint","Risk Awareness","Timing"]),"sources":[("icelandic-rune-poem",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"harvest","name":"The Harvest","canonical":"Ger / ár / Jera","historical":"Old English Ger, Scandinavian ár, and reconstructed Elder Futhark Jera are deliberately separate linguistic and historical layers.","meaning":"Seasonal/agricultural imagery is the safer common claim across separate poem traditions; no universal Jera stanza or cross-alphabet equivalence is asserted.","misuse":"Do not collapse Ger, ár, and reconstructed Jera or assign a universal divination meaning.","content":_content("The Harvest is the moment when effort becomes visible enough to evaluate. It asks you to receive what has ripened, acknowledge the work and conditions behind it, and return some of what you have gathered to the future.","Fruition, gratitude, timing, reciprocity, honest assessment.","Entitlement, scarcity panic, premature picking, measuring life only by yield.","Take stock without pretending the result came from effort alone. Celebrate what is ready, repair what was neglected, and decide which seeds deserve another season.","What has ripened, and what do I owe the conditions that made it possible?",["Fruition","Cycles","Reciprocity"],["Gratitude","Timing","Stewardship"]),"sources":[("bl-otho-bx",SourceRelationshipType.CONTEXTUAL_REFERENCE),("icelandic-rune-poem",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"need","name":"The Need","canonical":"Nýd / Nauðr","historical":"Old English Nýd and Scandinavian Nauðr occur in related but separately transmitted rune-poem traditions.","meaning":"Need or constraint is a poem-level image, not proof of fate, required hardship, or fixed fortune-telling.","misuse":"Do not romanticize hardship or equate Need with fate or a universal rune meaning.","content":_content("The Need does not make deprivation noble. It asks what the situation actually requires, what can be simplified, and where practical ingenuity can create a little more room to act.","Resourcefulness, realism, endurance, prioritization, practical care.","Scarcity identity, resignation, hoarding, overwork, romanticizing struggle.","Name the constraint in concrete terms and separate it from the story you have built around it. Ask for help, reduce the unnecessary, and choose the next action that restores options.","What is truly necessary now, and what burden have I mistaken for necessity?",["Necessity","Limits","Resourcefulness"],["Endurance","Prioritization","Support"]),"sources":[("bl-otho-bx",SourceRelationshipType.CONTEXTUAL_REFERENCE),("icelandic-rune-poem",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"sun","name":"The Sun","canonical":"Sigel / Sól","historical":"Old English Sigel and Icelandic Sól are poem-specific forms in distinct languages and traditions.","meaning":"Sun imagery is the conservative common denominator; no single solar-success meaning or predictive astrology is asserted.","misuse":"Do not import modern solar astrology or success guarantees.","content":_content("The Sun is not a promise that every problem will disappear. It is the clarity that lets you see what is happening, share warmth without performance, and act with confidence that remains answerable to reality.","Orientation, vitality, openness, confidence, truthful visibility.","Exposure, arrogance, forced positivity, burnout, needing to be seen.","Let clarity improve your next action rather than inflate your certainty. Share what is useful, protect what is tender, and notice whether your confidence leaves room for other people to be real.","What would honest visibility make possible here?",["Orientation","Vitality","Visibility"],["Confidence","Warmth","Perspective"]),"sources":[("bl-otho-bx",SourceRelationshipType.CONTEXTUAL_REFERENCE),("icelandic-rune-poem",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"rune-winning","name":"The Rune-Winning","canonical":"Óðinn — Hávamál 138–145","historical":"Óðinn's rune acquisition episode in Old Norse Hávamál 138–145, medieval Icelandic manuscript tradition; not a Viking-Age inscription.","meaning":"A poetic account of ordeal, learning, carving, reading, testing, and restraint; it does not establish rune casting or fixed rune meanings.","misuse":"Do not present Rúnatal as a Viking-Age manual, safe ritual, or evidence for modern rune divination.","content":_content("The Rune-Winning treats knowledge as something earned through attention, cost, and practice. It asks what you are willing to learn deeply enough to use responsibly—and what restraint must accompany any power you gain.","Study, courage, discipline, humility, responsible knowledge.","Grandiosity, self-harm, secrecy, hoarding insight, mistaking ordeal for proof.","Choose one question worth sustained study rather than collecting impressive symbols. Learn its language, test what you think you know, and set limits that keep dedication from becoming harm or performance.","What knowledge am I ready to practice responsibly, rather than merely possess?",["Earned Knowledge","Sacrifice","Responsibility"],["Study","Testing","Restraint","Transformation"]),"sources":[("havamal-openbook",SourceRelationshipType.TRANSLATION_EVIDENCE)]},
    {"slug":"world-tree","name":"The World Tree","canonical":"Yggdrasill — Völuspá / Grímnismál","historical":"Yggdrasill in Old Norse Eddic poetry, medieval Icelandic manuscript tradition.","meaning":"A mythic tree linking worlds and processes in variant poems; not one universal tree-of-life doctrine.","misuse":"Do not conflate Yggdrasill with a universal tree-of-life symbol or modern ecology teaching.","content":_content("The World Tree asks you to see the structures that hold different parts of life in relation. Roots, branches, weather, and strain belong to one living picture, but connection does not erase difference or guarantee permanence.","Interdependence, rootedness, perspective, resilience, belonging.","Enmeshment, abstraction, inherited burden, confusing connection with obligation.","Map the relationships that sustain the situation before choosing a solution. Strengthen a root, release a dead branch, or widen your view—but do not mistake a beautiful system for a harmless one.","Which connections sustain me, and which ones ask to be changed?",["Interdependence","Structure","Perspective"],["Resilience","Belonging","Change"]),"sources":[("poetic-edda-pending",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"seeress","name":"The Seeress","canonical":"Völuspá — völva","historical":"The völva speaker of Old Norse Völuspá, medieval Icelandic Edda manuscript tradition.","meaning":"A literary prophetic voice framing mythic history; not proof of a universal priestess office or psychic practice.","misuse":"Do not present the völva as a universal historical priestess role or modern psychic authority.","content":_content("The Seeress speaks from a position that is both powerful and bounded. Her invitation is to witness carefully, remember what has been hidden, and decide what truth requires of you before you turn insight into authority.","Witness, memory, discernment, perspective, responsible speech.","Omniscience, projection, manipulation, speaking for others, fatalism.","Treat insight as a responsibility to listen more closely, not as permission to control the story. Say what you know, name what you infer, and leave room for another person's account.","What truth am I witnessing, and what responsibility follows from seeing it?",["Witness","Memory","Speech"],["Discernment","Boundaries","Responsibility"]),"sources":[("poetic-edda-pending",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"thunderer","name":"The Thunderer","canonical":"Þórr — Þrymskviða / Gylfaginning","historical":"Þórr in Old Norse mythological literature, including Þrymskviða and Snorri's Gylfaginning, medieval Icelandic manuscripts.","meaning":"A mythic god with varied protective, conflict, and humorous roles; not a superhero, nationalist emblem, or rune answer.","misuse":"Do not reduce Þórr to modern superhero or nationalist imagery, or equate him with Þorn.","content":_content("The Thunderer brings force into a world that still needs judgment. Courage is not volume or domination; it is the willingness to protect what matters, repair what your strength has damaged, and laugh when pride gets too heavy.","Courage, protection, directness, humor, repair.","Brute force, pride, impulsiveness, retaliation, needing to win.","Use your strength where it creates safety rather than submission. Before escalating, ask what would actually repair the breach and whether your anger is serving protection or only proving that you can act.","What does protection require from my strength—and what does it require me to restrain?",["Protection","Courage","Repair"],["Humor","Directness","Restraint"]),"sources":[("poetic-edda-pending",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"counsel","name":"The Counsel","canonical":"Sigrdrífumál — rune instruction","historical":"Sigrdrífa's instruction to Sigurðr in Old Norse Sigrdrífumál, medieval Icelandic manuscript tradition.","meaning":"Instruction and ethical counsel in a heroic poem; no oath-centered identity, fixed rune meanings, or magical efficacy is asserted.","misuse":"Do not rename this card The Oath, invent rune procedures, or claim efficacy from the poem.","content":_content("The Counsel asks what guidance becomes when it is specific enough to practice. Advice is not control over another person; it is a responsibility to speak clearly, listen for consequences, and let knowledge change how you act.","Guidance, integrity, clarity, listening, practical wisdom.","Certainty, unsolicited advice, manipulation, moralizing, refusing correction.","Offer counsel only after understanding the situation you are entering. Let speech be precise, consent-aware, and accountable to results; good advice leaves the other person more capable, not more dependent.","What would make my guidance useful without making it a demand?",["Counsel","Responsibility","Discernment"],["Speech","Consent","Practice"]),"sources":[("sigrdrifumal-openbook",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
    {"slug":"ravens","name":"The Ravens","canonical":"Huginn and Muninn — Grímnismál / Gylfaginning","historical":"Huginn and Muninn in Old Norse Grímnismál 20 and Snorri's Gylfaginning, medieval Icelandic literary tradition.","meaning":"Two named ravens report to Óðinn in mythic literature; this does not prove a thought/memory system or divination practice.","misuse":"Do not turn the ravens into universal psychology, surveillance symbolism, or extremist iconography.","content":_content("The Ravens ask you to gather information without becoming captive to it. Observation becomes wisdom only when you can distinguish signal from noise, carry what you learn responsibly, and return to the world rather than hovering above it.","Observation, information, perspective, curiosity, discernment.","Surveillance, rumination, gossip, detachment, mistaking data for understanding.","Collect enough information to see the pattern, then decide what deserves action. Protect other people's privacy, check the source, and resist the comfort of watching when participation is required.","What am I learning, and how will I use that knowledge responsibly?",["Observation","Information","Discernment"],["Privacy","Perspective","Participation"]),"sources":[("poetic-edda-pending",SourceRelationshipType.CONTEXTUAL_REFERENCE)]},
)


def _source(session: Session, key: str) -> Source:
    data = _SOURCES[key]; citation_key = f"{CULTURAL_BATCH_04B_VERSION}:{key}"
    source = session.scalar(select(Source).where(Source.citation_key == citation_key))
    if source is None:
        source = Source(citation_key=citation_key, title=data["title"], source_type=data["source_type"], source_url=data["source_url"], language_code=data["language_code"], original_title=data["original_title"], translator_or_editor=data["translator_or_editor"], claim_supported=data["claim_supported"], notes=f"{CULTURAL_BATCH_04B_VERSION}\n{data['notes']}", evidence_review_status=ReviewStatus.UNREVIEWED, publication_status=PublicationStatus.DRAFT)
        session.add(source); session.flush()
    elif source.publication_status is PublicationStatus.DRAFT and source.evidence_review_status is ReviewStatus.UNREVIEWED:
        source.claim_supported = data["claim_supported"]; source.notes = f"{CULTURAL_BATCH_04B_VERSION}\n{data['notes']}"; session.flush()
    return source


def _link(session: Session, symbol: Symbol, source: Source, relationship: SourceRelationshipType, scope: str) -> None:
    note = f"{CULTURAL_BATCH_04B_VERSION}; claim scope: {scope}; pending or contextual sources do not verify unrelated cards; review remains unreviewed."
    link = session.scalar(select(SymbolSource).where(SymbolSource.symbol_id == symbol.id, SymbolSource.source_id == source.id))
    if link is None:
        session.add(SymbolSource(symbol_id=symbol.id, source_id=source.id, relationship_type=relationship, association_notes=note)); session.flush()
    elif symbol.publication_status is PublicationStatus.DRAFT and symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED:
        link.relationship_type = relationship; link.association_notes = note; session.flush()


def seed_cultural_batch_04b(session: Session) -> None:
    """Import Batch 04A as idempotent draft/unreviewed knowledge."""
    seed_knowledge(session)
    tradition = session.scalar(select(Tradition).where(Tradition.code == "nordic-runes-mythology"))
    if tradition is None:
        tradition = Tradition(code="nordic-runes-mythology", name="Nordic Runes / Mythology", description="Runic and medieval Norse literary traditions; evidence review is pending.")
        session.add(tradition); session.flush()
    sources = {key: _source(session, key) for key in _SOURCES}
    for dossier in _DOSSIERS:
        content = dossier["content"]
        symbol = session.scalar(select(Symbol).where(Symbol.tradition_id == tradition.id, Symbol.slug == dossier["slug"]))
        if symbol is None:
            symbol = Symbol(tradition_id=tradition.id, slug=dossier["slug"], canonical_name=dossier["canonical"], category="nordic-rune-or-mythology", historical_context=dossier["historical"], primary_source_meaning=dossier["meaning"], misuse_constraints=dossier["misuse"], historical_name_status=HistoricalNameType.UNCERTAIN, original_name=dossier["canonical"], original_language_code="non", translated_name=dossier["name"], translation_language_code="en", translation_notes="Original THE ORACLE title; not a definitive historical translation.", modern_name=dossier["name"], modern_interpretation=content["card_essence"], relevant_themes=content["core_themes"] + content["secondary_themes"], historical_evidence_review_status=ReviewStatus.UNREVIEWED, modern_interpretation_review_status=ReviewStatus.UNREVIEWED, publication_status=PublicationStatus.DRAFT)
            session.add(symbol); session.flush()
        elif symbol.publication_status is PublicationStatus.DRAFT and symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED:
            symbol.historical_context = dossier["historical"]; symbol.primary_source_meaning = dossier["meaning"]; symbol.misuse_constraints = dossier["misuse"]; symbol.modern_interpretation = content["card_essence"]; symbol.relevant_themes = content["core_themes"] + content["secondary_themes"]; session.flush()
        card = session.scalar(select(OracleCard).where(OracleCard.slug == f"the-{dossier['slug']}"))
        if card is None:
            card = OracleCard(slug=f"the-{dossier['slug']}", name=dossier["name"], subtitle=dossier["canonical"], description="Draft Cultural Knowledge Batch 04A Nordic Runes / Mythology import; evidence and interpretation remain unreviewed.", interpretation_content=content, publication_status=PublicationStatus.DRAFT); session.add(card); session.flush()
        elif card.publication_status is PublicationStatus.DRAFT:
            card.interpretation_content = content; session.flush()
        if session.scalar(select(CardSymbol).where(CardSymbol.card_id == card.id, CardSymbol.symbol_id == symbol.id)) is None:
            session.add(CardSymbol(card_id=card.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0)); session.flush()
        for source_key, relationship, scope in dossier.get("source_links", []):
            _link(session, symbol, sources[source_key], relationship, scope)


# Attach source scopes separately to keep dossier editorial text readable.
for _dossier in _DOSSIERS:
    if _dossier["slug"] == "rune-winning": _dossier["source_links"] = [("havamal-openbook", SourceRelationshipType.TRANSLATION_EVIDENCE, "Hávamál 138–145 only; independently checked passages")]
    elif _dossier["slug"] == "counsel": _dossier["source_links"] = [("sigrdrifumal-openbook", SourceRelationshipType.CONTEXTUAL_REFERENCE, "Sigrdrífumál counsel and rune-instruction lead; collation pending")]
    elif _dossier["slug"] in {"ice", "harvest", "need", "sun"}: _dossier["source_links"] = [("icelandic-rune-poem", SourceRelationshipType.CONTEXTUAL_REFERENCE, "Younger Futhark Icelandic poem context; not direct English quotation verification")]
    elif _dossier["slug"] in {"wealth", "thorn"}: _dossier["source_links"] = [("bl-otho-bx", SourceRelationshipType.CONTEXTUAL_REFERENCE, "Cotton Otho B X catalogue and Hickes transmission only; direct poem leaf unavailable")]
    else: _dossier["source_links"] = [("poetic-edda-pending", SourceRelationshipType.CONTEXTUAL_REFERENCE, "Edda contextual lead; direct stanza/chapter collation pending")]


__all__ = ["CULTURAL_BATCH_04B_VERSION", "seed_cultural_batch_04b"]
