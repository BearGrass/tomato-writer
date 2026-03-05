"""
质量检测服务模块
提供爽点检测、节奏检测等功能
针对番茄短篇优化
"""

import os
from pathlib import Path
from typing import Dict, Any, List
from .ai_client import call_llm_with_json, get_model_for_task

# Prompt 文件目录
PROMPT_DIR = Path(__file__).parent / "prompts"


def _load_prompt(filename: str) -> str:
    """加载 prompt 模板文件"""
    filepath = PROMPT_DIR / filename
    if filepath.exists():
        return filepath.read_text(encoding="utf-8")
    raise FileNotFoundError(f"Prompt file not found: {filename}")


def check_shuang(text: str) -> Dict[str, Any]:
    """
    爽点检测：分析文本中的爽点位置、类型、铺垫和释放效果

    Args:
        text: 待检测的文本

    Returns:
        爽点分析结果，包含：
        - score: 整体爽点评分（1-100）
        - summary: 整体评价
        - shuang_points: 爽点列表
        - issues: 问题列表
        - density: 爽点密度分析
        - recommendations: 优化建议
    """
    prompt_template = _load_prompt("check_shuang.txt")
    prompt = prompt_template.replace("{text}", text)
    return call_llm_with_json(prompt=prompt)


def check_pacing(text: str) -> Dict[str, Any]:
    """
    节奏检测：识别文本中节奏拖沓的段落

    Args:
        text: 待检测的文本

    Returns:
        节奏分析结果，包含：
        - score: 整体节奏评分（1-100）
        - summary: 整体评价
        - slow_parts: 拖沓段落列表
        - recommendations: 优化建议
    """
    prompt_template = _load_prompt("check_pacing.txt")
    prompt = prompt_template.replace("{text}", text)
    return call_llm_with_json(prompt=prompt)


def comprehensive_check(text: str) -> Dict[str, Any]:
    """
    综合质量检测：同时检测爽点和节奏

    Args:
        text: 待检测的文本

    Returns:
        综合分析结果
    """
    shuang_result = check_shuang(text)
    pacing_result = check_pacing(text)

    # 综合评分
    total_score = int((shuang_result.get("score", 0) + pacing_result.get("score", 0)) / 2)

    return {
        "total_score": total_score,
        "shuang_analysis": shuang_result,
        "pacing_analysis": pacing_result,
        "priority_issues": _get_priority_issues(shuang_result, pacing_result)
    }


def _get_priority_issues(shuang_result: Dict, pacing_result: Dict) -> List[Dict]:
    """提取优先级最高的问题"""
    issues = []

    # 从爽点分析中提取高严重度问题
    for issue in shuang_result.get("issues", []):
        if issue.get("severity") == "高" or issue.get("type") in ["铺垫不足", "释放仓促"]:
            issues.append({
                "source": "爽点分析",
                "type": issue.get("type"),
                "description": issue.get("description", issue.get("position")),
                "suggestion": issue.get("suggestion")
            })

    # 从节奏分析中提取高严重度问题
    for part in pacing_result.get("slow_parts", []):
        if part.get("severity") == "高":
            issues.append({
                "source": "节奏分析",
                "type": part.get("reason"),
                "position": part.get("position"),
                "description": part.get("detail"),
                "suggestion": part.get("suggestion")
            })

    return issues[:5]  # 返回前5个优先问题


# 保留旧接口兼容
def check_shuang_density(text: str) -> Dict[str, Any]:
    """兼容旧接口"""
    return check_shuang(text)


def check_hook_strength(text: str) -> Dict[str, Any]:
    """
    钩子强度检测：分析开篇吸引力和结尾悬念

    Args:
        text: 待检测的文本

    Returns:
        钩子分析结果
    """
    system_prompt = """你是专业的网文编辑，擅长分析小说的"钩子"设计。
请以JSON格式返回分析结果。"""

    prompt = f"""请分析以下文本的钩子强度：

{text}

请分析：
1. 开篇吸引力（1-10分）
2. 结尾悬念（1-10分）
3. 是否有让读者继续阅读的欲望

请以JSON格式返回：
{{
    "opening_score": 1-10,
    "opening_analysis": "分析说明",
    "ending_score": 1-10,
    "ending_analysis": "分析说明",
    "continue_reading_desire": "强/中/弱",
    "suggestions": ["建议1", "建议2"]
}}"""

    return call_llm_with_json(prompt=prompt, system=system_prompt)


def detect_ai_tone(text: str) -> Dict[str, Any]:
    """
    AI痕迹检测：分析文本中是否存在AI生成的痕迹

    Args:
        text: 待检测的文本

    Returns:
        AI痕迹分析结果
    """
    system_prompt = """你是专业的文学编辑，擅长识别AI生成内容的特点。
请以JSON格式返回分析结果。"""

    prompt = f"""请分析以下文本中的AI写作痕迹：

{text}

请识别以下AI写作特征：
1. 过于工整的句式结构
2. 刻板的过渡词
3. 缺乏生活化的表达
4. 人物对话过于书面化
5. 描写堆砌

请以JSON格式返回：
{{
    "human_score": 1-10,  // 10分=完全人类写作
    "ai_features": [
        {{
            "type": "特征类型",
            "example": "原文引用",
            "severity": "高/中/低"
        }}
    ],
    "humanize_suggestions": ["建议1", "建议2"]
}}"""

    return call_llm_with_json(prompt=prompt, system=system_prompt)