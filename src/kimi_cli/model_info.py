"""Model information and context size detection."""

import httpx
from typing import Dict, Optional

from kimi_cli.utils.logging import logger


# 常见模型的上下文大小映射表（作为备用）
MODEL_CONTEXT_SIZES: Dict[str, int] = {
    # OpenAI Models
    "gpt-4o": 128_000,
    "gpt-4o-mini": 128_000,
    "gpt-4-turbo": 128_000,
    "gpt-4": 8_192,
    "gpt-3.5-turbo": 16_385,
    # Anthropic Claude
    "claude-3-5-sonnet-20241022": 200_000,
    "claude-3-5-haiku-20241022": 200_000,
    "claude-3-opus-20240229": 200_000,
    "claude-3-sonnet-20240229": 200_000,
    "claude-3-haiku-20240307": 200_000,
    # DeepSeek
    "deepseek-ai/DeepSeek-V3": 65_536,
    "deepseek-chat": 65_536,
    # Qwen Models
    "Qwen/Qwen2.5-72B-Instruct": 131_072,
    "Qwen/Qwen2.5-7B-Instruct": 32_768,
    "Qwen/Qwen2.5-Coder-32B-Instruct": 131_072,
    "Qwen/Qwen3-VL-235B-A22B-Instruct": 32_768,
    # MiniMax
    "MiniMaxAI/MiniMax-M2": 128_000,
    "MiniMaxAI/MiniMax-01": 1_000_000,
    # Llama Models
    "meta-llama/Llama-3.3-70B-Instruct": 128_000,
    "meta-llama/Meta-Llama-3.1-405B-Instruct": 128_000,
    "meta-llama/Meta-Llama-3.1-70B-Instruct": 128_000,
    "meta-llama/Meta-Llama-3.1-8B-Instruct": 128_000,
    # Gemini
    "gemini-2.0-flash-exp": 1_000_000,
    "gemini-1.5-pro": 2_000_000,
    "gemini-1.5-flash": 1_000_000,
}


async def get_model_context_size_from_api(
    base_url: str, api_key: str, model: str
) -> Optional[int]:
    """
    尝试从 OpenAI-compatible API 的 /v1/models 端点获取模型上下文大小。

    Args:
        base_url: API base URL
        api_key: API key
        model: Model name

    Returns:
        Context size if found, None otherwise
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{base_url.rstrip('/')}/models/{model}",
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=5.0,
            )
            if response.status_code == 200:
                data = response.json()
                # 尝试常见的字段名
                for field in ["context_length", "max_context_length", "max_tokens"]:
                    if field in data:
                        context_size = int(data[field])
                        logger.info(
                            f"Retrieved context size from API: {model} = {context_size}"
                        )
                        return context_size
    except Exception as e:
        logger.debug(f"Failed to get model info from API: {e}")
    return None


def get_model_context_size_from_mapping(model: str) -> Optional[int]:
    """
    从内置映射表获取模型上下文大小。

    Args:
        model: Model name

    Returns:
        Context size if found, None otherwise
    """
    # 精确匹配
    if model in MODEL_CONTEXT_SIZES:
        logger.info(f"Found context size in mapping: {model} = {MODEL_CONTEXT_SIZES[model]}")
        return MODEL_CONTEXT_SIZES[model]

    # 模糊匹配（例如 model 可能包含版本号后缀）
    for known_model, context_size in MODEL_CONTEXT_SIZES.items():
        if known_model in model or model in known_model:
            logger.info(
                f"Found context size by fuzzy match: {model} ≈ {known_model} = {context_size}"
            )
            return context_size

    return None


async def detect_model_context_size(
    model: str,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    configured_size: Optional[int] = None,
) -> int:
    """
    智能检测模型上下文大小，优先级：
    1. 配置文件中的值（如果提供且合理）
    2. 从 API 查询
    3. 从内置映射表查找
    4. 使用保守的默认值

    Args:
        model: Model name
        base_url: API base URL (optional)
        api_key: API key (optional)
        configured_size: User configured size (optional)

    Returns:
        Detected context size
    """
    DEFAULT_CONTEXT_SIZE = 32_768  # 保守的默认值

    # 如果配置了合理的值，优先使用
    if configured_size and configured_size >= 1000:
        logger.info(f"Using configured context size: {configured_size}")
        return configured_size

    # 尝试从 API 获取
    if base_url and api_key:
        api_size = await get_model_context_size_from_api(base_url, api_key, model)
        if api_size:
            return api_size

    # 从映射表查找
    mapped_size = get_model_context_size_from_mapping(model)
    if mapped_size:
        return mapped_size

    # 使用默认值
    logger.warning(
        f"Could not determine context size for model '{model}', "
        f"using default: {DEFAULT_CONTEXT_SIZE}. "
        "Please configure 'max_context_size' in config.json for better accuracy."
    )
    return DEFAULT_CONTEXT_SIZE

