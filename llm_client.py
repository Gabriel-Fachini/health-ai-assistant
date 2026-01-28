"""LLM client library with LiteLLM for provider-agnostic access.

LiteLLM automatically detects and uses the appropriate API key based on the
model provider prefix (e.g., "anthropic/", "openai/", "gemini/").
It reads provider-specific API keys from environment variables:
- OPENAI_API_KEY for OpenAI models
- ANTHROPIC_API_KEY for Anthropic models  
- GOOGLE_API_KEY for Google/Gemini models
- And more: https://docs.litellm.ai/docs/set_keys
"""

import os
import logging
from typing import Optional, Generator, Any
from litellm import completion
from litellm.exceptions import (
    RateLimitError,
    Timeout,
    APIConnectionError,
    ServiceUnavailableError,
    InternalServerError,
)
from openai.types.chat import ChatCompletionMessageParam
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

logger = logging.getLogger(__name__)


# Define which exceptions should trigger a retry
RETRY_EXCEPTIONS = (
    RateLimitError,  # 429 rate limit errors
    Timeout,  # Request timeout
    APIConnectionError,  # Network issues
    ServiceUnavailableError,  # 503 service unavailable
    InternalServerError,  # 5xx server errors
)


def get_model() -> str:
    """Get the model to use from environment or default.
    
    Returns:
        Model string in format 'provider/model' or just 'model' for OpenAI
    """
    model = os.getenv("LLM_MODEL", "gpt-4.1-nano")
    
    # If model includes provider prefix (e.g., "anthropic/claude-3-sonnet"), use as-is
    # Otherwise, assume OpenAI
    return model


def get_fallback_models() -> Optional[list[str]]:
    """Get fallback models if configured.
    
    Returns:
        List of fallback model strings, or None if not configured
    """
    fallback = os.getenv("LLM_FALLBACK_MODELS")
    if fallback:
        return [m.strip() for m in fallback.split(",")]
    return None


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, max=10),
    retry=retry_if_exception_type(RETRY_EXCEPTIONS),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def send_message(
    messages: list[ChatCompletionMessageParam],
    model: Optional[str] = None,
    temperature: float = 0.5,
    max_tokens: Optional[int] = None,
    tools: Optional[list] = None,
) -> Any:
    """Send messages to LLM and return full response message.
    
    Automatically retries on rate limits, timeouts, and server errors
    with exponential backoff (max 3 attempts).
    
    Args:
        messages: List of chat messages
        model: Model to use (defaults to configured model)
        temperature: Temperature setting
        max_tokens: Max tokens for response
        tools: Tools/functions available to the model
        
    Returns:
        Response message object
    """
    if model is None:
        model = get_model()
    
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    
    if tools:
        kwargs["tools"] = tools
    
    # Add fallback models if configured
    fallback_models = get_fallback_models()
    if fallback_models:
        kwargs["fallbacks"] = fallback_models
        logger.info(f"Using model {model} with fallbacks: {fallback_models}")
    
    try:
        response = completion(**kwargs)
        # LiteLLM returns ModelResponse with standard OpenAI-compatible structure
        return response.choices[0].message  # type: ignore[union-attr]
    except Exception as e:
        logger.error(f"LLM request failed: {str(e)}")
        raise


def stream_message(
    messages: list[ChatCompletionMessageParam],
    model: Optional[str] = None,
    temperature: float = 0.5,
    max_tokens: Optional[int] = None,
    tools: Optional[list] = None,
) -> Generator[str, None, None]:
    """Note: This function does NOT use retry logic. Generators cannot be safely
    retried once they start yielding values, so transient errors (e.g.,
    timeouts, rate limits, or connection issues) will immediately raise an
    exception and terminate the stream.
    
    In contrast, the non-streaming message helpers in this module are wrapped
    with retry logic for improved resilience. As a result, streaming calls are
    inherently less resilient to transient failures than non-streaming calls.
    Callers should be prepared to handle exceptions and, if appropriate,
    retry the entire interaction at a higher level.
    
    Note: Streaming with function calls will still receive the full response.
    Only the final conversational response will be streamed.
    
    Args:
        messages: List of chat messages
        model: Model to use (defaults to configured model)
        temperature: Temperature setting
        max_tokens: Max tokens for response
        tools: Tools/functions available to the model
    """
    if model is None:
        model = get_model()
    
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "stream": True,
    }
    
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    
    if tools:
        kwargs["tools"] = tools
    
    # Add fallback models if configured
    fallback_models = get_fallback_models()
    if fallback_models:
        kwargs["fallbacks"] = fallback_models
        logger.info(f"Using model {model} with fallbacks: {fallback_models}")
    
    try:
        response = completion(**kwargs)
        # LiteLLM streaming returns chunks with .choices[0].delta.content
        for chunk in response:
            # Access delta content directly as per LiteLLM docs
            if chunk.choices[0].delta.content:  # type: ignore[union-attr]
                yield chunk.choices[0].delta.content  # type: ignore[union-attr]
    except Exception as e:
        logger.error(f"LLM streaming failed: {str(e)}")
        raise


class ConversationHistory:
    """Manage conversation history with system, user, and assistant messages."""

    def __init__(self, system_prompt: str = "You are a helpful assistant."):
        self.messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": system_prompt}
        ]

    def add_user_message(self, content: str) -> None:
        """Add user message to history."""
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str) -> None:
        """Add assistant message to history."""
        self.messages.append({"role": "assistant", "content": content})

    def add_tool_message(self, tool_call_id: str, content: str) -> None:
        """Add tool response message to history."""
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": content
        })

    def add_assistant_with_tool_calls(self, message) -> None:
        """Add assistant message with tool calls to history."""
        self.messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [{
                "id": tc.id,
                "type": tc.type,
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments
                }
            } for tc in message.tool_calls]
        })

    def get_messages(self) -> list[ChatCompletionMessageParam]:
        """Get current message history."""
        return self.messages