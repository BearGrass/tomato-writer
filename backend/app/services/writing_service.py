"""
写作服务模块
提供续写、改写、章节生成等功能
针对番茄短篇优化
"""

import os
from pathlib import Path
from typing import Optional, Generator
from .ai_client import call_llm, call_llm_stream, get_model_for_task

# Prompt 文件目录
PROMPT_DIR = Path(__file__).parent / "prompts"


def _load_prompt(filename: str) -> str:
    """加载 prompt 模板文件"""
    filepath = PROMPT_DIR / filename
    if filepath.exists():
        return filepath.read_text(encoding="utf-8")
    raise FileNotFoundError(f"Prompt file not found: {filename}")


def continue_writing(
    context: str,
    characters: str = "",
    instruction: str = "",
    stream: bool = False,
    model: str = None
):
    """
    续写功能：根据上下文继续写作（番茄短篇优化版）

    Args:
        context: 当前上下文（前文内容）
        characters: 角色信息（性格、说话风格等）
        instruction: 用户指令（续写方向或特殊要求）
        stream: 是否使用流式输出
        model: 指定模型，默认使用 generate 推荐模型

    Returns:
        续写的内容（字符串或生成器）
    """
    model = model or get_model_for_task("generate")

    # 加载 prompt 模板
    prompt_template = _load_prompt("continue_writing.txt")

    # 替换变量
    prompt = prompt_template.replace("{context}", context)
    prompt = prompt.replace("{characters}", characters or "无特殊角色信息")
    prompt = prompt.replace("{instruction}", instruction or "自然续写，保持风格一致")

    if stream:
        return call_llm_stream(prompt=prompt, model=model, temperature=0.8)
    return call_llm(prompt=prompt, model=model, temperature=0.8, max_tokens=800)


def rewrite_selection(
    original: str,
    instruction: str,
    model: str = None
) -> str:
    """
    改写功能：根据指令改写选中的文本

    Args:
        original: 原始文本
        instruction: 改写指令
        model: 指定模型

    Returns:
        改写后的内容
    """
    model = model or get_model_for_task("rewrite")

    system_prompt = """你是专业的小说编辑。请根据用户的要求改写文本。
要求：
1. 保持原文核心内容
2. 保持人物性格一致
3. 改写要自然流畅
4. 直接输出改写结果，不要解释"""

    prompt = f"""请根据以下要求改写文本：

## 原文
{original}

## 改写要求
{instruction}

请直接输出改写后的内容："""

    return call_llm(prompt=prompt, system=system_prompt, model=model, temperature=0.7)


def generate_chapter(
    outline: str,
    project_context: str,
    model: str = None
) -> str:
    """
    章节生成：根据大纲和项目背景生成完整章节

    Args:
        outline: 章节大纲
        project_context: 项目背景信息
        model: 指定模型

    Returns:
        生成的章节内容
    """
    model = model or get_model_for_task("generate")

    system_prompt = """你是专业的番茄短篇小说作家。
写作要求：
- 字数2000-3000字
- 开篇50字内要有冲突或悬念
- 每200字有情节推进或情绪变化
- 对话简短有力，每句不超过30字
- 禁止超过100字的纯描写或心理活动
- 章节结尾要有钩子"""

    prompt = f"""请根据以下信息生成章节内容：

## 章节大纲
{outline}

## 项目背景
{project_context}

请直接输出章节内容："""

    return call_llm(
        prompt=prompt,
        system=system_prompt,
        model=model,
        temperature=0.8,
        max_tokens=4000
    )


def expand_text(
    text: str,
    instruction: str = "扩写为更丰富的内容",
    model: str = None
) -> str:
    """
    扩写功能：将简短文字扩写为更丰富的内容

    Args:
        text: 原始文本
        instruction: 扩写要求
        model: 指定模型

    Returns:
        扩写后的内容
    """
    model = model or get_model_for_task("generate")

    system_prompt = """你是专业的小说作家。请扩写文本，增加细节和情节。
要求：
- 保持原文核心内容
- 增加细节描写（场景、动作、对话）
- 注意节奏，不要拖沓
- 直接输出扩写结果"""

    prompt = f"""请扩写以下文本：

## 原文
{text}

## 扩写要求
{instruction}

请直接输出扩写后的内容："""

    return call_llm(prompt=prompt, system=system_prompt, model=model, temperature=0.7)


def polish_text(
    text: str,
    direction: str = "使文字更加流畅优美",
    model: str = None
) -> str:
    """
    润色功能：优化文字表达

    Args:
        text: 原始文本
        direction: 润色方向
        model: 指定模型

    Returns:
        润色后的内容
    """
    model = model or get_model_for_task("rewrite")

    system_prompt = """你是专业的文字编辑。请润色文本。
要求：
- 保持原文核心内容和风格
- 优化句式结构和用词
- 增强文字表现力
- 直接输出润色结果"""

    prompt = f"""请润色以下文本：

## 原文
{text}

## 润色方向
{direction}

请直接输出润色后的内容："""

    return call_llm(prompt=prompt, system=system_prompt, model=model, temperature=0.6)