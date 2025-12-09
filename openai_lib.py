from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from dotenv import load_dotenv
from typing import Optional
import os

load_dotenv()

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    """Get or create OpenAI client instance (singleton pattern)."""
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client


def send_message(
    messages: list[ChatCompletionMessageParam],
    model: str = "gpt-4.1-nano",
    temperature: float = 0.5,
    max_tokens: Optional[int] = None,
) -> str:
    """Send messages to OpenAI and return assistant response."""
    client = get_client()
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content or ""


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

    def get_messages(self) -> list[ChatCompletionMessageParam]:
        """Get current message history."""
        return self.messages