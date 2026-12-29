"""Allowlisted cultural recipes and validated personalized guidance."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Mapping

from app.schemas.talisman import TalismanModelOutput, TalismanRecommendation


@dataclass(frozen=True)
class TalismanRecipe:
    recipe_id: str
    label: str
    symbol: str
    hexagram_number: int
    line_structure: tuple[str, ...]
    explanation: str
    suggested_inscription: str
    composition_ids: tuple[str, str]
    keywords: tuple[str, ...]
    classical_quotation: str = ""
    source_attribution: str = ""
    modern_interpretation: str = ""
    motif_guidance: str = ""
    explanation_zh: str = ""
    source_attribution_zh: str = ""
    modern_interpretation_zh: str = ""
    motif_guidance_zh: str = ""
    review_status: str = "draft-unreviewed"


RECIPE_CATALOG: Mapping[str, TalismanRecipe] = {
    "growth-sheng-46": TalismanRecipe(
        "growth-sheng-46", "Growth", "升 / Sheng", 46,
        ("broken", "broken", "broken", "solid", "solid", "broken"),
        "The record's tree-growing-from-earth image supports a visual language of incremental ascent while keeping historical evidence separate from the studio's original composition.",
        "一步一稳", ("steady-growth", "rising-beyond"),
        ("grow", "growth", "career", "build", "progress", "事业", "成长", "发展"),
        "地中生木，升；君子以順德，積小以高大。", "Xiang Commentary, Hexagram 46 (dossier source record; draft/unreviewed)",
        "A modern editorial reading of gradual development, not a prediction or a universal historical meaning.",
        "Layered roots, rising stems, and open vertical space can suggest effort accumulating over time.",
        "这段历史材料与现代编辑解读都保留在草稿状态；本次只把渐进发展作为反思角度，而不是预言。",
        "《象》传，第四十六卦（编辑来源记录；草稿/未审核）",
        "关于循序积累、时机与小步前进的当代编辑解读；不是历史上的护符公式。",
        "层叠的根、向上的枝干和开阔的垂直空间，是原创视觉隐喻，不是历史证据。",
    ),
    "protection-gen-52": TalismanRecipe(
        "protection-gen-52", "Protection", "艮 / Gen", 52,
        ("solid", "broken", "broken", "solid", "broken", "broken"),
        "Mountain and shelter motifs are editorial associations for a protective atmosphere, not historical proof of a talisman design.",
        "给自己留白", ("mountain-sanctuary", "quiet-shelter"),
        ("protect", "safe", "boundary", "rest", "defend", "保护", "边界", "安全", "休息", "评价", "委屈", "外界干扰"),
        "艮其背，不獲其身；行其庭，不見其人。无咎。", "Zhouyi, Hexagram 52 (dossier source record; draft/unreviewed)",
        "A modern editorial reading of stillness and boundaries, distinct from historical proof of personal self-care.",
        "Mountain contours and sheltered negative space can support a visual pause without implying danger or certainty.",
        "这段历史材料与现代编辑解读保持分开；本次只把停留与边界作为可观察的反思角度。",
        "《周易》艮卦（编辑来源记录；草稿/未审核）",
        "关于边界与有目的的静止的当代编辑解读；不是说历史文本规定了现代自我照护。",
        "山的轮廓与被保护的留白是原创视觉隐喻，不是古代护符实践的证据。",
    ),
    "connection-xian-31": TalismanRecipe(
        "connection-xian-31", "Connection", "咸 / Xian", 31,
        ("broken", "solid", "solid", "solid", "broken", "broken"),
        "Paired forms and open space are original visual metaphors for receptivity.",
        "听见彼此", ("together-in-flight", "lotus-harmony"),
        ("connect", "relationship", "love", "friend", "belong", "连接", "关系", "感情", "恋爱", "伴侣"),
        "咸，亨，利貞，取女吉。", "Zhouyi, Hexagram 31 (dossier source record; draft/unreviewed)",
        "A modern editorial reading of mutual attention and relationship, not a deterministic promise about partnership.",
        "Paired birds and balanced water forms can express reciprocity while leaving room for difference.",
        "这次推荐把相互回应作为现代反思角度；历史文本、当代编辑文字和个人题词彼此分开。",
        "《周易》咸卦（编辑来源记录；草稿/未审核）",
        "关于相互回应与倾听的当代编辑解读；不是对关系结果的确定性承诺。",
        "成对的形态与开放空间是原创视觉隐喻，用来表达互相靠近时仍保有差异。",
    ),
    "transformation-ge-49": TalismanRecipe(
        "transformation-ge-49", "Transformation", "革 / Ge", 49,
        ("solid", "solid", "broken", "solid", "solid", "broken"),
        "Breaking light and water are original composition choices for transition.",
        "为变化留门", ("breaking-dawn", "wings-of-change"),
        ("change", "transform", "leave", "transition", "different", "改变", "转变", "换工作", "换一个方向"),
        "革，已日乃孚。元亨利貞，悔亡。", "Zhouyi, Hexagram 49 (dossier source record; draft/unreviewed)",
        "A modern editorial reading of change and deliberate transition, not a guarantee that change will succeed.",
        "A breaking horizon and shifting wings can make room for a chosen next form without erasing the past.",
        "这次推荐把改变理解为需要辨认时机的过程；它不是对未来结果的保证。",
        "《周易》革卦（编辑来源记录；草稿/未审核）",
        "关于及时改变与负责地修订的当代编辑解读；不是要求断裂或冲动转向。",
        "破晓的光线与流动的水面是原创视觉隐喻，让下一种形态有空间出现。",
    ),
    "renewal-fu-24": TalismanRecipe(
        "renewal-fu-24", "Renewal", "復 / Fu", 24,
        ("broken", "broken", "broken", "broken", "broken", "solid"),
        "New shoots and morning light are original visual metaphors for re-emergence.",
        "从今天再起", ("returning-spring", "plum-in-bloom"),
        ("renew", "return", "again", "recover", "begin again", "更新", "恢复", "重新", "重来"),
        "復，亨。出入无疾，朋來无咎。反復其道，七日來復，利有攸往。", "Zhouyi, Hexagram 24 (dossier source record; draft/unreviewed)",
        "A modern editorial reading of return and renewed attention, not a medical or financial prediction.",
        "Returning paths and small shoots can suggest a next beginning while honoring the time already spent.",
        "这次推荐把回返与重新投入作为反思角度；它不对康复、财务或时间表作预测。",
        "《周易》复卦（编辑来源记录；草稿/未审核）",
        "关于回返与重新专注的当代编辑解读；不是对个人恢复时间的承诺。",
        "回返的路径与新芽是原创视觉隐喻，承认已经走过的时间，也为下一步留出空间。",
    ),
    "patience-jian-53": TalismanRecipe(
        "patience-jian-53", "Patience", "漸 / Jian", 53,
        ("solid", "broken", "broken", "solid", "solid", "broken"),
        "A long horizon and measured spacing are original studio choices for gradual development.",
        "慢一点也在路上", ("long-journey", "still-waters"),
        ("patience", "wait", "slow", "timing", "unfold", "耐心", "等待", "焦虑", "无法工作", "迷茫", "选择哪条路", "等一等", "慢下来", "展开"),
        "漸女歸吉，利貞。", "Zhouyi, Hexagram 53 (dossier source record; draft/unreviewed)",
        "A modern editorial reading of sequence and timing, not a claim that delay is always wise.",
        "A distant path and measured marks can give gradual movement a visible rhythm without prescribing an outcome.",
        "这次推荐把顺序与时机作为现代反思角度；慢下来并不等于任何情况下都应该等待。",
        "《周易》渐卦（编辑来源记录；草稿/未审核）",
        "关于顺序与成熟的当代编辑解读；不是保证等待一定带来想要的结果。",
        "远方的路径与有节奏的标记是原创视觉隐喻，用来呈现渐进，而不是规定结局。",
    ),
}


def detect_language(intention: str) -> str:
    has_cjk = any("\u3400" <= char <= "\u9fff" for char in intention)
    has_latin = any(char.isascii() and char.isalpha() for char in intention)
    if has_cjk and has_latin:
        return "mixed"
    return "zh" if has_cjk else "en"


def _understanding(intention: str, language: str) -> str:
    clean = intention.strip()
    if language == "zh":
        return f"我把你的问题理解为：{clean}"
    if language == "mixed":
        return f"我把你的问题理解为 / I hear your question as: {clean}"
    return f'I hear your question as: “{clean}”'


def _guidance(recipe: TalismanRecipe, intention: str, language: str) -> tuple[str, str, str, str]:
    if language == "zh":
        return (
            f"你的问题指向当下的具体处境（{intention.strip()}），也保留了一个更深的愿望：希望以自己的节奏找到可行的一步。这个文化起点提供的是反思角度，不是预言。",
            "传统文本层与这次现代编辑解读都强调可观察的过程；它适合帮助你分辨现在能做的事与仍需等待的事。",
            recipe.motif_guidance,
            f"这句原创个人题词把你的问题放回当下：{recipe.suggested_inscription}。它不是古代引文。",
        )
    return (
        f"Your question names a present situation ({intention.strip()}) and a deeper wish for a workable next step. {recipe.label} is a reflective lens, not a prediction.",
        f"The historical layer and this modern editorial reading of {recipe.label} both keep attention on process; use it to notice what can move now and what needs time.",
        recipe.motif_guidance,
        f"This original personal inscription returns the question to the present: {recipe.suggested_inscription}. It is not an ancient quotation.",
    )


def _validated_result(recipe: TalismanRecipe, *, source: str, intention: str | None = None, model: TalismanModelOutput | None = None) -> TalismanRecommendation:
    language = model.language if model else detect_language(intention or "")
    understanding = model.intention_understanding if model else _understanding(intention or "", language)
    if model:
        recommendation_reason = model.recommendation_reason
        cultural_connection = model.cultural_connection
        motif_guidance = model.motif_guidance
        suggested_inscription = model.suggested_inscription
        inscription_meaning = model.inscription_meaning
    else:
        recommendation_reason, cultural_connection, motif_guidance, inscription_meaning = _guidance(recipe, intention or "", language)
        suggested_inscription = recipe.suggested_inscription
        if language == "zh":
            cultural_connection = recipe.explanation_zh or cultural_connection
            motif_guidance = recipe.motif_guidance_zh or motif_guidance
    if language == "zh":
        source_attribution = recipe.source_attribution_zh or recipe.source_attribution
        modern_interpretation = recipe.modern_interpretation_zh or recipe.modern_interpretation
    else:
        source_attribution = recipe.source_attribution
        modern_interpretation = recipe.modern_interpretation
    return TalismanRecommendation(
        recipe_id=recipe.recipe_id, composition_ids=list(recipe.composition_ids), label=recipe.label, symbol=recipe.symbol,
        hexagram_number=recipe.hexagram_number, line_structure=list(recipe.line_structure), explanation=recommendation_reason,
        suggested_inscription=suggested_inscription, source=source, review_status="draft-unreviewed",
        language=language, intention_understanding=understanding, recommendation_reason=recommendation_reason,
        cultural_connection=cultural_connection, motif_guidance=motif_guidance, inscription_meaning=inscription_meaning,
        classical_quotation=recipe.classical_quotation, source_attribution=source_attribution,
        modern_interpretation=modern_interpretation,
    )


def validate_recommendation(payload: TalismanModelOutput | dict[str, object], *, intention: str | None = None) -> TalismanRecommendation:
    if isinstance(payload, dict) and payload.get("recipe_id") not in RECIPE_CATALOG:
        raise ValueError("unknown recipe")
    model = payload if isinstance(payload, TalismanModelOutput) else TalismanModelOutput.model_validate(payload)
    recipe = RECIPE_CATALOG.get(model.recipe_id)
    if recipe is None:
        raise ValueError("unknown recipe")
    if list(recipe.composition_ids) != model.composition_ids:
        raise ValueError("unknown or incompatible composition")
    if intention and model.language != detect_language(intention):
        raise ValueError("provider language does not match intention")
    recipe = RECIPE_CATALOG[model.recipe_id]
    normalized_quote = re.sub(r"[\s《》〈〉，。；：、,.!?！？]", "", recipe.classical_quotation)
    normalized_inscription = re.sub(r"[\s《》〈〉，。；：、,.!?！？]", "", model.suggested_inscription)
    if len(normalized_inscription) >= 2 and normalized_inscription in normalized_quote:
        raise ValueError("provider reused a historical quotation as personal inscription")
    return _validated_result(recipe, source="openai_compatible", intention=intention, model=model)


def fallback_recommendation(intention: str) -> TalismanRecommendation:
    lowered = intention.casefold()
    for recipe in RECIPE_CATALOG.values():
        if any(keyword.casefold() in lowered for keyword in recipe.keywords):
            return _validated_result(recipe, source="mock-fallback", intention=intention)
    return _validated_result(RECIPE_CATALOG["growth-sheng-46"], source="mock-fallback", intention=intention)
