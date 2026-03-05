# AI Services for Tomato Writer

from .ai_client import (
    call_llm,
    call_llm_stream,
    call_llm_with_json,
    get_model_for_task,
    AIClientError
)
from .writing_service import (
    continue_writing,
    rewrite_selection,
    generate_chapter,
    expand_text,
    polish_text
)
from .quality_service import (
    check_shuang,
    check_pacing,
    comprehensive_check,
    check_hook_strength,
    detect_ai_tone,
    # 兼容旧接口
    check_shuang_density
)
from .enhance_service import (
    add_shuang_point,
    strengthen_hook,
    humanize_text,
    add_details,
    optimize_pacing,
    enhance_emotion,
    simplify_redundancy,
    auto_enhance
)

__all__ = [
    # AI Client
    "call_llm",
    "call_llm_stream",
    "call_llm_with_json",
    "get_model_for_task",
    "AIClientError",
    # Writing Service
    "continue_writing",
    "rewrite_selection",
    "generate_chapter",
    "expand_text",
    "polish_text",
    # Quality Service
    "check_shuang",
    "check_pacing",
    "comprehensive_check",
    "check_hook_strength",
    "detect_ai_tone",
    "check_shuang_density",  # 兼容旧接口
    # Enhance Service
    "add_shuang_point",
    "strengthen_hook",
    "humanize_text",
    "add_details",
    "optimize_pacing",
    "enhance_emotion",
    "simplify_redundancy",
    "auto_enhance",
]