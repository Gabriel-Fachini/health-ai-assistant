from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from typing import Optional, Generator
import logging
from config import Config

logger = logging.getLogger(__name__)

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    """Get or create OpenAI client instance (singleton pattern)."""
    global _client
    if _client is None:
        _client = OpenAI(api_key=Config.OPENAI_API_KEY)
    return _client


def send_message(
    messages: list[ChatCompletionMessageParam],
    model: str = "gpt-4.1-nano",
    temperature: float = 0.5,
    max_tokens: Optional[int] = None,
    tools: Optional[list] = None,
):
    """Send messages to OpenAI and return full response object."""
    client = get_client()
    
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    
    if tools:
        kwargs["tools"] = tools
    
    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message


def stream_message(
    messages: list[ChatCompletionMessageParam],
    model: str = "gpt-4.1-nano",
    temperature: float = 0.5,
    max_tokens: Optional[int] = None,
    tools: Optional[list] = None,
) -> Generator[str, None, None]:
    """Stream messages from OpenAI and yield text chunks.
    
    Note: Streaming with function calls will still receive the full response.
    Only the final conversational response will be streamed.
    
    Args:
        messages: List of chat messages
        model: Model to use
        temperature: Temperature setting
        max_tokens: Max tokens for response
        tools: Tools/functions available to the model
        
    Yields:
        Text chunks from the response
    """
    client = get_client()
    
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": True,
    }
    
    if tools:
        kwargs["tools"] = tools
    
    with client.chat.completions.create(**kwargs) as stream:
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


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