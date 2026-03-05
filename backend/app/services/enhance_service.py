"""
内容增强服务模块
提供增加爽点、强化钩子、人性化文本等功能
"""

from typing import Optional
from .ai_client import call_llm, get_model_for_task
from .prompts.enhance import (
    ADD_SHUANG_POINT_PROMPT,
    STRENGTHEN_HOOK_PROMPT,
    HUMANIZE_TEXT_PROMPT,
    ADD_DETAILS_PROMPT,
    OPTIMIZE_PACING_PROMPT,
    ENHANCE_EMOTION_PROMPT,
    SIMPLIFY_REDUNDANCY_PROMPT
)


def add_shuang_point(
    text: str,
    context: str = "",
    model: str = None
) -> str:
    """
    为文本增加爽点元素

    Args:
        text: 原始文本
        context: 上下文信息（可选）
        model: 指定模型

    Returns:
        增加爽点后的文本
    """
    model = model or get_model_for_task("rewrite")
    prompt = ADD_SHUANG_POINT_PROMPT.format(
        text=text,
        context=context or "无特殊上下文"
    )
    return call_llm(prompt=prompt, model=model, temperature=0.7)


def strengthen_hook(
    text: str,
    next_chapter_hint: str = "",
    model: str = None
) -> str:
    """
    强化章节结尾的钩子效果

    Args:
        text: 原始文本
        next_chapter_hint: 下章内容提示（可选）
        model: 指定模型

    Returns:
        强化钩子后的文本
    """
    model = model or get_model_for_task("rewrite")
    prompt = STRENGTHEN_HOOK_PROMPT.format(
        text=text,
        next_chapter_hint=next_chapter_hint or "无下章提示"
    )
    return call_llm(prompt=prompt, model=model, temperature=0.7)


def humanize_text(
    text: str,
    model: str = None
) -> str:
    """
    人性化文本，消除 AI 写作痕迹

    Args:
        text: 原始文本
        model: 指定模型

    Returns:
        人性化后的文本
    """
    model = model or get_model_for_task("rewrite")
    prompt = HUMANIZE_TEXT_PROMPT.format(text=text)
    return call_llm(prompt=prompt, model=model, temperature=0.8)


def add_details(
    text: str,
    detail_type: str = "场景和人物细节",
    model: str = None
) -> str:
    """
    为文本增加细节描写

    Args:
        text: 原始文本
        detail_type: 细节类型（场景/人物/动作/心理等）
        model: 指定模型

    Returns:
        增加细节后的文本
    """
    model = model or get_model_for_task("generate")
    prompt = ADD_DETAILS_PROMPT.format(
        text=text,
        detail_type=detail_type
    )
    return call_llm(prompt=prompt, model=model, temperature=0.7)


def optimize_pacing(
    text: str,
    diagnosis: str = "节奏需要优化",
    direction: str = "张弛有度",
    model: str = None
) -> str:
    """
    优化文本的叙事节奏

    Args:
        text: 原始文本
        diagnosis: 节奏问题诊断
        direction: 优化方向
        model: 指定模型

    Returns:
        优化节奏后的文本
    """
    model = model or get_model_for_task("rewrite")
    prompt = OPTIMIZE_PACING_PROMPT.format(
        text=text,
        diagnosis=diagnosis,
        direction=direction
    )
    return call_llm(prompt=prompt, model=model, temperature=0.6)


def enhance_emotion(
    text: str,
    emotion_type: str = "一般情感",
    model: str = None
) -> str:
    """
    增强文本的情感表达

    Args:
        text: 原始文本
        emotion_type: 情感类型（爱情/友情/亲情/悲伤/愤怒等）
        model: 指定模型

    Returns:
        增强情感后的文本
    """
    model = model or get_model_for_task("rewrite")
    prompt = ENHANCE_EMOTION_PROMPT.format(
        text=text,
        emotion_type=emotion_type
    )
    return call_llm(prompt=prompt, model=model, temperature=0.8)


def simplify_redundancy(
    text: str,
    model: str = None
) -> str:
    """
    简化文本中的冗余内容

    Args:
        text: 原始文本
        model: 指定模型

    Returns:
        简化后的文本
    """
    model = model or get_model_for_task("rewrite")
    prompt = SIMPLIFY_REDUNDANCY_PROMPT.format(text=text)
    return call_llm(prompt=prompt, model=model, temperature=0.5)


def auto_enhance(
    text: str,
    enhancements: list = None,
    model: str = None
) -> dict:
    """
    自动增强文本（组合多种增强功能）

    Args:
        text: 原始文本
        enhancements: 要执行的增强操作列表
                     可选: ["humanize", "add_details", "strengthen_hook"]
        model: 指定模型

    Returns:
        包含增强结果和过程的字典
    """
    if enhancements is None:
        enhancements = ["humanize", "add_details"]

    result = {
        "original": text,
        "enhancements_applied": [],
        "final_text": text
    }

    current_text = text

    for enhancement in enhancements:
        try:
            if enhancement == "humanize":
                current_text = humanize_text(current_text, model)
                result["enhancements_applied"].append("humanize")
            elif enhancement == "add_details":
                current_text = add_details(current_text, model=model)
                result["enhancements_applied"].append("add_details")
            elif enhancement == "strengthen_hook":
                current_text = strengthen_hook(current_text, model=model)
                result["enhancements_applied"].append("strengthen_hook")
            elif enhancement == "optimize_pacing":
                current_text = optimize_pacing(current_text, model=model)
                result["enhancements_applied"].append("optimize_pacing")
            elif enhancement == "enhance_emotion":
                current_text = enhance_emotion(current_text, model=model)
                result["enhancements_applied"].append("enhance_emotion")
        except Exception as e:
            result.setdefault("errors", []).append({
                "enhancement": enhancement,
                "error": str(e)
            })

    result["final_text"] = current_text
    return result