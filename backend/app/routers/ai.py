"""
AI 功能路由
支持 SSE 流式输出
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
from enum import Enum
import json

from ..services import (
    continue_writing,
    rewrite_selection,
    check_shuang,
    check_pacing,
    comprehensive_check,
    check_hook_strength,
    detect_ai_tone,
    add_shuang_point,
    strengthen_hook,
    humanize_text,
    auto_enhance
)

router = APIRouter()


# ============== 请求模型 ==============

class ContinueRequest(BaseModel):
    """续写请求"""
    context: str  # 当前上下文
    characters: Optional[str] = ""  # 角色信息
    instruction: Optional[str] = ""  # 用户指令
    stream: Optional[bool] = True  # 是否流式输出


class RewriteRequest(BaseModel):
    """改写请求"""
    original: str  # 原始文本
    instruction: str  # 改写指令
    stream: Optional[bool] = True


class CheckType(str, Enum):
    """检测类型"""
    shuang = "shuang"  # 爽点检测
    pacing = "pacing"  # 节奏检测
    hook = "hook"      # 钩子检测
    ai_tone = "ai_tone"  # AI痕迹检测
    comprehensive = "comprehensive"  # 综合检测


class CheckRequest(BaseModel):
    """质量检测请求"""
    text: str
    check_type: CheckType = CheckType.shuang


class EnhanceRequest(BaseModel):
    """一键优化请求"""
    text: str
    operations: Optional[List[str]] = ["humanize", "add_details"]  # 要执行的操作
    stream: Optional[bool] = True


class EnhanceSingleRequest(BaseModel):
    """单项优化请求"""
    text: str
    context: Optional[str] = ""  # 上下文（可选）


# ============== 辅助函数 ==============

def create_sse_stream(generator):
    """创建 SSE 流"""
    def stream():
        for chunk in generator:
            # SSE 格式：data: {json}\n\n
            yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
        # 发送结束标记
        yield "data: [DONE]\n\n"
    return stream()


def create_sse_text(text: str):
    """将文本转为 SSE 流"""
    def stream():
        # 分块发送（按句子分割）
        sentences = []
        current = ""
        for char in text:
            current += char
            if char in "。！？\n":
                sentences.append(current)
                current = ""
        if current:
            sentences.append(current)

        for sentence in sentences:
            yield f"data: {json.dumps({'content': sentence}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"
    return stream()


# ============== API 端点 ==============

@router.post("/continue", summary="AI 续写")
async def ai_continue(request: ContinueRequest):
    """
    AI 续写功能

    根据当前上下文续写内容，支持流式输出。

    参数：
    - context: 当前上下文（前文内容）
    - characters: 角色信息（性格、说话风格等）
    - instruction: 用户指令（续写方向或特殊要求）
    - stream: 是否流式输出（默认 true）
    """
    try:
        if request.stream:
            generator = continue_writing(
                context=request.context,
                characters=request.characters or "",
                instruction=request.instruction or "",
                stream=True
            )
            return StreamingResponse(
                create_sse_stream(generator),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                }
            )
        else:
            result = continue_writing(
                context=request.context,
                characters=request.characters or "",
                instruction=request.instruction or "",
                stream=False
            )
            return {"content": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 续写失败：{str(e)}")


@router.post("/rewrite", summary="AI 改写")
async def ai_rewrite(request: RewriteRequest):
    """
    AI 改写功能

    根据用户指令改写选中的文本。

    参数：
    - original: 原始文本
    - instruction: 改写指令
    - stream: 是否流式输出（默认 true）
    """
    try:
        result = rewrite_selection(
            original=request.original,
            instruction=request.instruction
        )

        if request.stream:
            return StreamingResponse(
                create_sse_text(result),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                }
            )
        else:
            return {"content": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 改写失败：{str(e)}")


@router.post("/check", summary="质量检测")
async def ai_check(request: CheckRequest):
    """
    AI 质量检测

    检测类型：
    - shuang: 爽点检测（分析爽点位置、类型、铺垫释放效果）
    - pacing: 节奏检测（识别拖沓段落）
    - hook: 钩子检测（分析开篇吸引力和结尾悬念）
    - ai_tone: AI痕迹检测（识别AI写作特征）
    - comprehensive: 综合检测（同时进行多种检测）

    参数：
    - text: 待检测文本
    - check_type: 检测类型（默认 shuang）
    """
    try:
        if request.check_type == CheckType.shuang:
            result = check_shuang(request.text)
        elif request.check_type == CheckType.pacing:
            result = check_pacing(request.text)
        elif request.check_type == CheckType.hook:
            result = check_hook_strength(request.text)
        elif request.check_type == CheckType.ai_tone:
            result = detect_ai_tone(request.text)
        elif request.check_type == CheckType.comprehensive:
            result = comprehensive_check(request.text)
        else:
            raise HTTPException(status_code=400, detail=f"未知的检测类型：{request.check_type}")

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"质量检测失败：{str(e)}")


@router.post("/enhance", summary="一键优化")
async def ai_enhance(request: EnhanceRequest):
    """
    AI 一键优化

    支持的操作：
    - humanize: 人性化文本
    - add_details: 增加细节
    - strengthen_hook: 强化钩子
    - optimize_pacing: 优化节奏
    - enhance_emotion: 增强情感

    参数：
    - text: 待优化文本
    - operations: 要执行的操作列表（默认 ["humanize", "add_details"]）
    - stream: 是否流式输出
    """
    try:
        result = auto_enhance(
            text=request.text,
            enhancements=request.operations
        )

        if request.stream:
            return StreamingResponse(
                create_sse_text(result["final_text"]),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                }
            )
        else:
            return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"一键优化失败：{str(e)}")


@router.post("/enhance/shuang", summary="增加爽点")
async def ai_add_shuang(request: EnhanceSingleRequest):
    """
    AI 增加爽点

    为文本自然地增加爽点元素。
    """
    try:
        result = add_shuang_point(
            text=request.text,
            context=request.context or ""
        )
        return {"content": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"增加爽点失败：{str(e)}")


@router.post("/enhance/hook", summary="强化钩子")
async def ai_strengthen_hook(request: EnhanceSingleRequest):
    """
    AI 强化钩子

    强化章节结尾的钩子效果，吸引读者继续阅读。
    """
    try:
        result = strengthen_hook(
            text=request.text,
            next_chapter_hint=request.context or ""
        )
        return {"content": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"强化钩子失败：{str(e)}")


@router.post("/enhance/humanize", summary="人性化文本")
async def ai_humanize(request: EnhanceSingleRequest):
    """
    AI 人性化文本

    消除 AI 写作痕迹，使文本更自然。
    """
    try:
        result = humanize_text(request.text)
        return {"content": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"人性化失败：{str(e)}")