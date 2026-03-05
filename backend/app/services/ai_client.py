"""
AI Client for DashScope (阿里云百炼) API
使用 OpenAI 兼容模式调用百炼 API，支持流式输出和多模型切换
"""

import os
import json
import logging
from typing import Generator, Optional, Dict, Any
from functools import wraps
import time

from openai import OpenAI

# Configure logging
logger = logging.getLogger(__name__)

# API Configuration
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "sk-sp-35f40a088b014d1ca02afe9020351377")
DASHSCOPE_BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://coding.dashscope.aliyuncs.com/v1")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "qwen3.5-plus")

# Model selection for different tasks
MODEL_CONFIG = {
    "generate": "qwen3.5-plus",   # 续写/生成
    "rewrite": "qwen3.5-plus",    # 改写/优化
    "check": "qwen3.5-plus",      # 质量检测
    "batch": "qwen3.5-plus"       # 批量检查
}

# Initialize OpenAI client
_client = None


def _get_client() -> OpenAI:
    """获取或创建 OpenAI 客户端"""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=DASHSCOPE_API_KEY,
            base_url=DASHSCOPE_BASE_URL
        )
    return _client


class AIClientError(Exception):
    """自定义 AI 客户端错误"""
    pass


def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """
    重试装饰器，用于处理临时性 API 错误
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except AIClientError as e:
                    last_error = e
                    if attempt < max_retries - 1:
                        logger.warning(f"API call failed (attempt {attempt + 1}/{max_retries}): {e}")
                        time.sleep(delay * (attempt + 1))  # 递增延迟
                    continue
            raise AIClientError(f"Failed after {max_retries} retries: {last_error}")
        return wrapper
    return decorator


def _build_messages(prompt: str, system: str = "") -> list:
    """构建消息格式"""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return messages


@retry_on_failure(max_retries=3, delay=1.0)
def call_llm(
    prompt: str,
    system: str = "",
    model: str = None,
    temperature: float = 0.7,
    max_tokens: int = 2000
) -> str:
    """
    同步调用百炼大模型

    Args:
        prompt: 用户提示词
        system: 系统提示词
        model: 模型名称，默认使用 DEFAULT_MODEL
        temperature: 温度参数，控制创造性 (0-1)
        max_tokens: 最大生成 token 数

    Returns:
        生成的文本内容

    Raises:
        AIClientError: API 调用失败时抛出
    """
    client = _get_client()
    model = model or DEFAULT_MODEL
    messages = _build_messages(prompt, system)

    logger.debug(f"Calling LLM with model={model}, temperature={temperature}")

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        content = response.choices[0].message.content
        logger.debug(f"LLM response length: {len(content) if content else 0}")
        return content

    except Exception as e:
        error_msg = f"百炼API错误: {str(e)}"
        logger.error(error_msg)
        raise AIClientError(error_msg)


def call_llm_stream(
    prompt: str,
    system: str = "",
    model: str = None,
    temperature: float = 0.7
) -> Generator[str, None, None]:
    """
    流式调用百炼大模型，返回生成器

    Args:
        prompt: 用户提示词
        system: 系统提示词
        model: 模型名称，默认使用 DEFAULT_MODEL
        temperature: 温度参数，控制创造性 (0-1)

    Yields:
        增量生成的文本片段

    Raises:
        AIClientError: API 调用失败时抛出
    """
    client = _get_client()
    model = model or DEFAULT_MODEL
    messages = _build_messages(prompt, system)

    logger.debug(f"Starting streaming LLM call with model={model}")

    try:
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            stream=True
        )

        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    except Exception as e:
        error_msg = f"百炼API错误: {str(e)}"
        logger.error(error_msg)
        raise AIClientError(error_msg)


def call_llm_with_json(
    prompt: str,
    system: str = "",
    model: str = None
) -> Dict[str, Any]:
    """
    调用大模型并解析 JSON 返回
    用于质量检测等需要结构化输出的场景

    Args:
        prompt: 用户提示词
        system: 系统提示词
        model: 模型名称，默认使用 check 推荐模型

    Returns:
        解析后的 JSON 字典

    Raises:
        AIClientError: API 调用失败或 JSON 解析失败时抛出
    """
    result = call_llm(
        prompt=prompt,
        system=system + "\n\n请严格以JSON格式返回结果，不要包含其他内容。",
        model=model or MODEL_CONFIG["check"],
        temperature=0.3  # 低温度保证稳定性
    )

    # 尝试提取 JSON
    try:
        # 处理可能的 markdown 代码块
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result.strip())
    except json.JSONDecodeError as e:
        logger.error(f"JSON解析失败: {e}\n原始返回: {result}")
        raise AIClientError(f"JSON解析失败: {e}")


def get_model_for_task(task_type: str) -> str:
    """
    根据任务类型获取推荐的模型

    Args:
        task_type: 任务类型 (generate, rewrite, check, batch)

    Returns:
        推荐的模型名称
    """
    return MODEL_CONFIG.get(task_type, DEFAULT_MODEL)