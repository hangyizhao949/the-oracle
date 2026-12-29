"""Draft import for Cultural Knowledge Batch 01A I Ching dossiers."""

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


CULTURAL_BATCH_01A_VERSION = "cultural-batch-01a"


def _content(
    *,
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
            "traditional_layer": "Cautious paraphrase of the quoted guaci, Tuan, and Xiang; not a definitive translation.",
            "modern_editorial": "Card Essence, Light, Shadow, Guidance, Reflection Question, and themes are original modern editorial work.",
            "historical_evidence": "Historical quotation evidence is preserved in linked draft Source records and remains unreviewed.",
        },
    ).model_dump()


_DOSSIERS: tuple[dict[str, object], ...] = (
    {
        "slug": "zhun",
        "name": "The Beginning",
        "han": "屯",
        "pinyin": "Zhūn",
        "number": 3,
        "gua": "水雷屯",
        "source_url": "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/01%E5%B1%AF",
        "traditional_meaning": "The guaci joins an auspicious beginning with difficulty, restraint about proceeding, and establishing support. The Tuan describes difficulty when firm and yielding forces first meet; the Xiang gives cloud and thunder with 經綸. These are cautious paraphrases, not a definitive translation.",
        "misuse": "Do not present beginning amid difficulty, 建侯, or 經綸 as a universal political, psychological, or predictive teaching.",
        "quotes": (
            ("guaci", "屯：元、亨、利、貞。勿用有攸往，利建侯。", "The page displays the guaci in two lines; 元亨利貞 is not assigned one definitive English translation."),
            ("tuan", "《彖》曰：屯，剛柔始交而難生，動乎險中，大亨貞。雷雨之動滿盈，天造草昧，宜建侯而不寧。", "The Tuan continuation is shown before the Xiang heading; Kong Yingda notes remain a separate layer."),
            ("xiang", "《象》曰：雲雷屯，君子以經綸。", "經綸 is retained without an asserted single English gloss."),
        ),
        "content": _content(
            essence="Beginnings rarely arrive cleanly. The Beginning asks you to respect the difficulty of first formation: gather support, make a workable structure, and let the next step become visible before demanding a complete map.",
            light="Resourcefulness, patience, collaboration, constructive planning, and the courage to give an uncertain beginning a steady form.",
            shadow="Panic, premature action, mistaking difficulty for failure, or waiting for rescue instead of building the support the moment requires.",
            guidance="Name the first condition that needs structure. Seek practical support, move one step at a time, and resist forcing certainty before the situation has taken shape.",
            question="What needs structure and support before I ask it to grow?",
            core=["Beginning", "Emergence", "Difficulty", "Formation"],
            secondary=["Patience", "Support", "Timing", "Structure", "Constructive Action"],
        ),
    },
    {
        "slug": "xu", "name": "The Waiting", "han": "需", "pinyin": "Xū", "number": 5, "gua": "水天需",
        "source_url": "https://zh.wikisource.org/zh/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/02%E9%9C%80",
        "traditional_meaning": "The guaci names trust, favorable unfolding, uprightness, and crossing a great river. The Tuan places danger ahead while strength does not fall into it; the Xiang uses clouds above heaven and banquet/rest imagery. These are interpretive paraphrases.",
        "misuse": "Do not turn waiting into passivity, avoidance, or a forecast; 光亨貞吉 and 利涉大川 have no single asserted English translation.",
        "quotes": (
            ("guaci", "需：有孚，光亨貞吉，利涉大川。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：需，須也，險在前也。剛健而不陷，其義不困窮矣。「需有孚，光亨貞吉」，位乎天位，以正中也。利涉大川，往有功也。", "Punctuation follows the checked rendering; no definitive translation is asserted."),
            ("xiang", "《象》曰：雲上於天，需，君子以飲食宴樂。", "Later explanatory notes are not folded into the Xiang quotation."),
        ),
        "content": _content(
            essence="Waiting is not empty time. The Waiting asks you to let conditions gather, protect your attention, and prepare for movement without forcing an answer before the path is ready.",
            light="Patience, trust, preparation, composure, and well-timed action.",
            shadow="Passivity, anxious postponement, wishful waiting, or confusing caution with avoidance.",
            guidance="Name what is genuinely not ready yet. Use the interval to strengthen your footing, gather information, and decide what evidence would make the next step responsible.",
            question="What can I prepare while I wait, without trying to control the timing?",
            core=["Waiting", "Readiness", "Timing"],
            secondary=["Trust", "Preparation", "Restraint", "Discernment"],
        ),
    },
    {
        "slug": "tai", "name": "The Harmony", "han": "泰", "pinyin": "Tài", "number": 11, "gua": "地天泰",
        "source_url": "https://zh.wikisource.org/zh-hans/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/02%E6%B3%B0",
        "traditional_meaning": "The Tuan describes heaven-earth and upper-lower exchange; the Xiang assigns the ruler work of shaping and supporting what is fitting. The guaci's small going/great coming is retained without a definitive translation.",
        "misuse": "君子/小人, ruler language, and 左右民 require historical context and are not modern inclusion or emotional-safety claims.",
        "quotes": (
            ("guaci", "泰：小往大來，吉亨。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：「泰，小往大來，吉亨」，則是天地交而萬物通也，上下交而其志同也。內陽而外陰，內健而外順。內君子而外小人，君子道長，小人道消也。", "The checked page preserves historical hierarchical language; no modern social claim is inferred."),
            ("xiang", "《象》曰：天地交，泰。后以財成天地之道，輔相天地之宜，以左右民。", "后 and 左右民 are retained as source language and not modernized."),
        ),
        "content": _content(
            essence="Harmony is an active balance, not a demand for sameness. The Harmony invites you to notice where exchange is possible, where support is mutual, and what shared conditions let different strengths work together.",
            light="Reciprocity, openness, cooperation, balance, and generous coordination.",
            shadow="Conflict avoidance, forced agreement, over-accommodation, or mistaking comfort for justice.",
            guidance="Look for the exchange that is actually working. Contribute clearly, receive support without erasing difference, and repair the imbalance before calling a situation harmonious.",
            question="Where could a more honest exchange create room for everyone involved?",
            core=["Exchange", "Balance", "Flourishing"],
            secondary=["Cooperation", "Reciprocity", "Stewardship", "Proportion"],
        ),
    },
    {
        "slug": "pi", "name": "The Divide", "han": "否", "pinyin": "Pǐ", "number": 12, "gua": "天地否",
        "source_url": "https://zh.wikisource.org/zh-hant/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/02%E5%90%A6",
        "traditional_meaning": "The guaci depicts blocked exchange; the Tuan says heaven-earth and upper-lower do not meet; the Xiang counsels frugal virtue and avoiding danger. These are cautious textual paraphrases.",
        "misuse": "Do not use political 君子/小人 language to diagnose people or groups; The Divide is an editorial title, not a literal translation.",
        "quotes": (
            ("guaci", "否之匪人，不利君子貞。大往小來。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：「否之匪人，不利君子貞，大往小來」，則是天地不交，而萬物不通也；上下不交，而天下無邦也。內陰而外陽，內柔而外剛，內小人而外君子，小人道長，君子道消也。", "Later explanatory glosses remain distinct from the Tuan quotation."),
            ("xiang", "《象》曰：天地不交，否。君子以儉德辟難，不可榮以祿。", "Textual match observed in one accessible witness."),
        ),
        "content": _content(
            essence="When connection breaks down, forcing an exchange may only deepen the divide. This card invites you to recognize where communication has become blocked, protect what remains steady, and consider what conditions would make meaningful reconnection possible.",
            light="Discernment, restraint, self-protection, patience, and clear boundaries.",
            shadow="Isolation, stagnation, suspicion, emotional shutdown, or calling disconnection peace.",
            guidance="Observe the pattern without dramatizing it. Protect what must be protected, reduce needless expenditure, and wait for a truthful opening rather than forcing contact.",
            question="What has gone quiet, and what would an honest next signal look like?",
            core=["Separation", "Blocked Exchange", "Conservation"],
            secondary=["Discernment", "Restraint", "Boundaries", "Patience"],
        ),
    },
    {
        "slug": "fu", "name": "The Awakening", "han": "復", "pinyin": "Fù", "number": 24, "gua": "地雷復",
        "source_url": "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/03%E5%BE%A9",
        "traditional_meaning": "The guaci describes return and a seven-day return; the Tuan describes returning strength moving through yielding; the Xiang gives thunder within earth and seasonal closure. These are paraphrases, not a personal timetable.",
        "misuse": "Do not turn 七日 into a personal schedule or present awakening and therapeutic recovery as ancient psychological concepts.",
        "quotes": (
            ("guaci", "復：亨。出入無疾，朋來無咎。反復其道，七日來復，利有攸往。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：「復，亨」，剛反動而以順行，是以「出入無疾」，「朋來無咎」。反復其道，七日來復，天行也。「利有攸往」，剛長也。復，其見天地之心乎？", "Punctuation follows the checked rendering."),
            ("xiang", "《象》曰：雷在地中，復。先王以至日閉關，商旅不行，后不省方。", "Seasonal explanations in later notes remain separate."),
        ),
        "content": _content(
            essence="Awakening can be quiet: a return of attention, courage, or direction beneath the surface. The Awakening invites you to notice what is beginning again before demanding that it become dramatic.",
            light="Renewal, responsiveness, humility, patience, and a fresh beginning.",
            shadow="Repeating old patterns, nostalgia, premature certainty, or mistaking a brief impulse for lasting change.",
            guidance="Follow the small return that proves itself through practice. Re-enter carefully, restore what matters, and let consistency—not intensity—show whether the change is real.",
            question="What is quietly returning in me, and how can I tend it without rushing?",
            core=["Return", "Renewal", "Re-emergence"],
            secondary=["Rhythm", "Humility", "Patience", "Recommitment"],
        ),
    },
    {
        "slug": "kan", "name": "The Deep Water", "han": "坎", "pinyin": "Kǎn", "number": 29, "gua": "習坎",
        "source_url": "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/03%E5%9D%8E",
        "traditional_meaning": "The guaci names repeated danger and trust; the Tuan develops repeated danger, water that does not fill, and conduct that keeps faith; the Xiang gives water repeatedly arriving and constant virtue/practice.",
        "misuse": "Do not equate 坎 with trauma, illness, fate, or a required ordeal; state-defense language is historical commentary.",
        "quotes": (
            ("guaci", "習坎：有孚，維心亨，行有尚。", "The heading and continuation together establish the guaci; independent corroboration remains pending."),
            ("tuan", "《彖》曰：「習坎」，重險也。水流而不盈，行險而不失其信。「維心亨」，乃以剛中也。「行有尚」，往有功也。天險不可升也，地險山川丘陵也，王公設險以守其國，險之時用大矣哉！", "Source separates Tuan text from Kong Yingda's notes."),
            ("xiang", "《象》曰：水洊至，「習坎」。君子以常德行，習教事。", "洊 is retained rather than modernized."),
        ),
        "content": _content(
            essence="Deep water asks for skill rather than bravado. The Deep Water invites you to respect difficulty, keep a trustworthy inner practice, and move through uncertainty one reliable action at a time.",
            light="Courage, steadiness, honesty, adaptability, and practiced resilience.",
            shadow="Dread, overwhelm, secrecy, compulsive testing, or treating danger as identity.",
            guidance="Name the real risk and the support available to you. Keep your commitments small and repeatable; seek help when the depth exceeds what you can safely hold alone.",
            question="What steady practice helps me remain trustworthy when circumstances feel unsafe?",
            core=["Danger", "Continuity", "Inner Trust"],
            secondary=["Practice", "Resilience", "Boundaries", "Support"],
        ),
    },
    {
        "slug": "xian", "name": "The Influence", "han": "咸", "pinyin": "Xián", "number": 31, "gua": "澤山咸",
        "source_url": "https://zh.wikisource.org/zh-hant/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/04%E5%92%B8",
        "traditional_meaning": "The Tuan describes mutual response between firm and yielding forces and broadens it to heaven, people, and peace; the Xiang gives mountain above marsh and receptive emptiness. Marriage and gender language remain historical context.",
        "misuse": "Do not turn historical marriage or male/female language into universal relationship rules; modern consent and psychology are editorial extensions.",
        "quotes": (
            ("guaci", "咸：亨，利貞，取女吉。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：咸，感也。柔上而剛下，二氣感應以相與。止而說，男下女，是以「亨，利貞」，「取女吉」也。天地感而萬物化生，聖人感人心而天下和平。觀其所感，而天地萬物之情可見矣。", "Relationship language is retained as historical context, not modern advice."),
            ("xiang", "《象》曰：山上有澤，咸。君子以虛受人。", "Textual match observed in one accessible witness."),
        ),
        "content": _content(
            essence="Influence is not control. The Influence asks you to notice what moves between people, what you receive with openness, and how your presence changes a room without needing to dominate it.",
            light="Receptivity, empathy, mutuality, listening, and thoughtful presence.",
            shadow="Manipulation, projection, people-pleasing, porous boundaries, or mistaking intensity for intimacy.",
            guidance="Notice the direction of influence before acting. Stay receptive without surrendering judgment, and make your own contribution clear enough that mutuality does not become silent pressure.",
            question="What am I receiving from this relationship, and what am I quietly asking it to become?",
            core=["Influence", "Responsiveness", "Receptivity"],
            secondary=["Mutuality", "Listening", "Discernment", "Boundaries"],
        ),
    },
    {
        "slug": "sheng", "name": "The Ascent", "han": "升", "pinyin": "Shēng", "number": 46, "gua": "地風升",
        "source_url": "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/05%E5%8D%87",
        "traditional_meaning": "The Tuan emphasizes timely rising, yielding conduct, central strength, and a fulfilled aim; the Xiang gives a tree growing from earth and accumulating the small. 元亨 and great-person language remain un-translated formulae.",
        "misuse": "Do not present rising, great-person imagery, or southward symbolism as a modern career guarantee or meritocratic destiny.",
        "quotes": (
            ("guaci", "升：元亨，用見大人，勿恤。南征吉。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：柔以時升。巽而順，剛中而應，是以大亨。用見大人，勿恤，有慶也。南征吉，志行也。", "元亨 is not assigned a single English translation."),
            ("xiang", "《象》曰：地中生木，升。君子以順德，積小以高大。", "Later explanatory notes remain separate."),
        ),
        "content": _content(
            essence="Ascent is made of increments. The Ascent invites you to honor patient growth, accept guidance without shrinking yourself, and let repeated small acts become a path with real height.",
            light="Persistence, humility, mentorship, steady growth, and practical progress.",
            shadow="Status hunger, comparison, overextension, dependence on approval, or skipping foundations.",
            guidance="Choose the next reachable increment and the person or practice that can support it. Build patiently, review your footing, and let progress remain sustainable rather than spectacular.",
            question="What small, repeatable action would make my next stage of growth more real?",
            core=["Growth", "Ascent", "Accumulation"],
            secondary=["Timing", "Humility", "Mentorship", "Persistence"],
        ),
    },
    {
        "slug": "ge", "name": "The Turning", "han": "革", "pinyin": "Gé", "number": 49, "gua": "澤火革",
        "source_url": "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/05%E9%9D%A9",
        "traditional_meaning": "The Tuan links change to water/fire incompatibility, timing, trust, and historical revolution; the Xiang gives fire in a marsh and calendrical timing. These are historical textual layers, not universal mandates.",
        "misuse": "The checked page displays 己日 while other renderings may show 巳日; do not generalize the Tang/Wu revolution examples into personal or political instructions.",
        "quotes": (
            ("guaci", "革：己日乃孚，元亨利貞，悔亡。", "The checked page displays 己日; character and punctuation variants are recorded without resolving them."),
            ("tuan", "《彖》曰：革，水火相息，二女同居，其志不相得，曰「革」。己日乃孚，革而信也。文明以說，大亨以正，革而當，其悔乃亡。天地革而四時成，湯武革命，順乎天而應乎人，革之時義大矣哉！", "Historical political examples remain contextual; independent corroboration is pending."),
            ("xiang", "《象》曰：澤中有火，革。君子以治曆明時。", "Textual match observed in one accessible witness."),
        ),
        "content": _content(
            essence="Turning means changing direction with responsibility. The Turning asks you to distinguish necessary transformation from restless novelty, build trust for the change, and let timing make the decision legible.",
            light="Courage, honesty, adaptability, timing, and accountable renewal.",
            shadow="Impulsiveness, rupture for its own sake, self-dramatization, or using change to avoid repair.",
            guidance="Name what no longer fits and what must be protected. Explain the change, test its timing, and make the smallest responsible move that can restore alignment.",
            question="What needs to change, and what trust must be built before I change it?",
            core=["Transformation", "Timing", "Trust"],
            secondary=["Renewal", "Discernment", "Accountability", "Courage"],
        ),
    },
    {
        "slug": "jian", "name": "The Gradual Path", "han": "漸", "pinyin": "Jiàn", "number": 53, "gua": "風山漸",
        "source_url": "https://zh.wikisource.org/zh-hant/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/05%E6%BC%B8",
        "traditional_meaning": "The Tuan defines gradual advance, proper place, and movement that is not exhausted; the Xiang gives a tree on a mountain and cultivating virtue/custom. Marriage and 正邦 remain historical context.",
        "misuse": "Do not universalize marriage imagery or equate gradual progress with moral superiority; this card emphasizes sequence and maturation, not The Ascent's cumulative upward growth.",
        "quotes": (
            ("guaci", "漸：女歸吉，利貞。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：漸，之進也。「女歸吉」也。進得位，往有功也。進以正，可以正邦也。其位剛，得中也。止而巽，動不窮也。", "Marriage and 正邦 language remain historical context."),
            ("xiang", "《象》曰：山上有木，漸。君子以居賢德善俗。", "Textual match observed in one accessible witness."),
        ),
        "content": _content(
            essence="Some changes cannot be hurried without losing what gives them meaning. The Gradual Path invites you to respect the order in which things unfold, allowing each stage to find its place before reaching for the next.",
            light="Patience, consistency, humility, steadiness, and durable progress.",
            shadow="Perfectionism, drift, comparison, fear of visibility, or treating slowness as failure.",
            guidance="Set a pace you can repeat. Mark the small evidence of movement, accept seasons of preparation, and change direction only when the path—not impatience—calls for it.",
            question="What would steady progress look like if I stopped measuring it by speed?",
            core=["Gradual Development", "Proper Sequence", "Maturation"],
            secondary=["Patience", "Consistency", "Humility", "Sustainability"],
        ),
    },
    {
        "slug": "wei-ji", "name": "The Unfinished", "han": "未濟", "pinyin": "Wèi Jì", "number": 64, "gua": "火水未濟",
        "source_url": "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93%E6%AD%A3%E7%BE%A9/06%E6%9C%AA%E6%BF%9F",
        "traditional_meaning": "The guaci says the unfinished can flourish but warns of the small fox wetting its tail; the Tuan says it has not exited the center, cannot carry through, yet has responsive potential; the Xiang gives fire above water and careful differentiation/placement.",
        "misuse": "Do not turn the fox image into a prediction; completion, resilience, and capacity are modern editorial language.",
        "quotes": (
            ("guaci", "未濟：亨，小狐汔濟，濡其尾，無攸利。", "Text observed in one accessible witness; independent corroboration remains pending."),
            ("tuan", "《彖》曰：「未濟，亨」，柔得中也。「小狐汔濟」，未出中也。「濡其尾，無攸利」，不續終也。雖不當位，剛柔應也。", "The Tuan's qualification remains separate from later notes."),
            ("xiang", "《象》曰：火在水上，未濟。君子以慎辨物居方。", "Textual match observed in one accessible witness."),
        ),
        "content": _content(
            essence="The Unfinished is not a verdict. It is a threshold where care matters: distinguish what is ready, conserve the strength to continue, and let incomplete work teach you what still needs attention.",
            light="Humility, discernment, persistence, flexibility, and honest assessment.",
            shadow="Premature closure, exhaustion, impatience, denial of risk, or abandoning the work at the final threshold.",
            guidance="Inventory what is complete, unstable, and still unknown. Continue with care rather than force, and make the next choice that preserves your capacity to finish well.",
            question="What remains unfinished because it needs more care, not more pressure?",
            core=["Incompletion", "Transition", "Discernment"],
            secondary=["Persistence", "Caution", "Placement", "Capacity"],
        ),
    },
)


def _get_or_create_source(session: Session, dossier: dict[str, object], layer: str, quotation: str, variant: str) -> Source:
    key = f"{CULTURAL_BATCH_01A_VERSION}:hexagram-{dossier['number']}:{layer}"
    source = session.scalar(select(Source).where(Source.citation_key == key))
    notes = (
        f"{CULTURAL_BATCH_01A_VERSION}\n"
        "This is a quotation evidence record, not an independent historical work; multiple records may point to the same source URL.\n"
        f"Layer: {layer}\n"
        f"Exact quotation: {quotation}\n"
        f"Observed variant or limitation: {variant}\n"
        "Textual match observed in one accessible witness; independent corroboration pending.\n"
        "Formal source evidence review remains unreviewed."
    )
    if source is None:
        source = Source(
            citation_key=key,
            source_type=SourceType.PRIMARY,
            title=f"Zhouyi Zhengyi — Hexagram {dossier['number']} {dossier['han']} ({layer})",
            source_url=dossier["source_url"],
            claim_supported=f"Supports the {layer} quotation for Hexagram {dossier['number']}; historical interpretation remains unreviewed.",
            evidence_review_status=ReviewStatus.UNREVIEWED,
            publication_status=PublicationStatus.DRAFT,
            notes=notes,
        )
        session.add(source)
        session.flush()
    else:
        if source.evidence_review_status is not ReviewStatus.UNREVIEWED or source.publication_status is not PublicationStatus.DRAFT:
            raise ValueError(f"Batch 01A only updates draft, unreviewed source {key}")
        source.source_url = dossier["source_url"]
        source.claim_supported = f"Supports the {layer} quotation for Hexagram {dossier['number']}; historical interpretation remains unreviewed."
        source.notes = notes
        session.flush()
    return source


def _ensure_source_link(session: Session, symbol: Symbol, source: Source, layer: str) -> None:
    link = session.scalar(
        select(SymbolSource).where(
            SymbolSource.symbol_id == symbol.id,
            SymbolSource.source_id == source.id,
        )
    )
    if link is None:
        session.add(
            SymbolSource(
                symbol_id=symbol.id,
                source_id=source.id,
                relationship_type=SourceRelationshipType.HISTORICAL_EVIDENCE,
                association_notes=f"{CULTURAL_BATCH_01A_VERSION}; {layer} quotation; formal evidence review remains unreviewed.",
            )
        )
        session.flush()


def _ensure_card_symbol(session: Session, card: OracleCard, symbol: Symbol) -> None:
    association = session.scalar(
        select(CardSymbol).where(CardSymbol.card_id == card.id, CardSymbol.symbol_id == symbol.id)
    )
    if association is None:
        session.add(CardSymbol(card_id=card.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0))
        session.flush()


def seed_cultural_batch_01a(session: Session) -> None:
    """Import Batch 01A as deterministic draft/unreviewed knowledge records."""
    seed_knowledge(session)
    tradition = session.scalar(select(Tradition).where(Tradition.code == "iching"))
    if tradition is None:
        raise ValueError("Batch 01A requires the existing iching tradition")

    for dossier in _DOSSIERS:
        symbol = session.scalar(
            select(Symbol).where(Symbol.tradition_id == tradition.id, Symbol.slug == dossier["slug"])
        )
        if symbol is None:
            symbol = Symbol(
                tradition_id=tradition.id,
                slug=dossier["slug"],
                canonical_name=f"{dossier['han']} ({dossier['pinyin']}) — Hexagram {dossier['number']}",
                category="hexagram",
                historical_context=dossier["traditional_meaning"],
                primary_source_meaning="No definitive English translation is asserted; see linked quotation sources and their limitations.",
                misuse_constraints=dossier["misuse"],
                historical_name_status=HistoricalNameType.HISTORICALLY_ATTESTED,
                original_name=dossier["han"],
                original_language_code="zh-Hant",
                translated_name=dossier["name"],
                translation_language_code="en",
                translation_notes="Original Oracle card title; not a definitive translation of the hexagram name.",
                modern_name=dossier["name"],
                modern_interpretation=dossier["content"]["card_essence"],
                relevant_themes=dossier["content"]["core_themes"] + dossier["content"]["secondary_themes"],
                historical_evidence_review_status=ReviewStatus.UNREVIEWED,
                modern_interpretation_review_status=ReviewStatus.UNREVIEWED,
                publication_status=PublicationStatus.DRAFT,
            )
            session.add(symbol)
            session.flush()
        elif symbol.publication_status is not PublicationStatus.DRAFT or symbol.historical_evidence_review_status is not ReviewStatus.UNREVIEWED or symbol.modern_interpretation_review_status is not ReviewStatus.UNREVIEWED:
            raise ValueError(f"Batch 01A only updates draft, unreviewed symbol {dossier['slug']}")

        card = session.scalar(select(OracleCard).where(OracleCard.slug == dossier["slug"]))
        if card is None:
            card = OracleCard(
                slug=dossier["slug"],
                name=dossier["name"],
                subtitle=f"{dossier['han']} — Hexagram {dossier['number']}",
                description="Draft cultural research import; historical evidence and modern interpretation remain unreviewed.",
                interpretation_content=dossier["content"],
                publication_status=PublicationStatus.DRAFT,
            )
            session.add(card)
            session.flush()
        elif card.publication_status is not PublicationStatus.DRAFT:
            raise ValueError(f"Batch 01A only updates draft card {dossier['slug']}")
        else:
            card.interpretation_content = dossier["content"]

        _ensure_card_symbol(session, card, symbol)
        for layer, quotation, variant in dossier["quotes"]:
            source = _get_or_create_source(session, dossier, layer, quotation, variant)
            _ensure_source_link(session, symbol, source, layer)


__all__ = ["CULTURAL_BATCH_01A_VERSION", "seed_cultural_batch_01a"]
