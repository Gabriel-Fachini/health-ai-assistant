"""Unit tests for the LLM client with mocked LiteLLM."""

from unittest.mock import patch

from llm_client import ConversationHistory, get_fallback_models, get_model, send_message


class TestConversationHistory:
    """Test ConversationHistory class."""

    def test_init_with_system_prompt(self):
        """Test initialization with system prompt."""
        history = ConversationHistory(system_prompt="You are a helpful assistant.")
        assert len(history.messages) == 1
        assert history.messages[0]["role"] == "system"
        assert history.messages[0]["content"] == "You are a helpful assistant."

    def test_add_user_message(self):
        """Test adding a user message."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_user_message("Hello!")

        assert len(history.messages) == 2
        assert history.messages[1]["role"] == "user"
        assert history.messages[1]["content"] == "Hello!"

    def test_add_assistant_message(self):
        """Test adding an assistant message."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_assistant_message("Hello! How can I help?")

        assert len(history.messages) == 2
        assert history.messages[1]["role"] == "assistant"
        assert history.messages[1]["content"] == "Hello! How can I help?"

    def test_add_tool_message(self):
        """Test adding a tool result message."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_tool_message("call_123", "Result from tool")

        assert len(history.messages) == 2
        assert history.messages[1]["role"] == "tool"
        assert history.messages[1]["tool_call_id"] == "call_123"
        assert history.messages[1]["content"] == "Result from tool"

    def test_get_messages(self):
        """Test getting all messages."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_user_message("Hello!")
        history.add_assistant_message("Hi there!")

        messages = history.get_messages()
        assert len(messages) == 3
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"
        assert messages[2]["role"] == "assistant"


class TestGetModel:
    """Test model configuration functions."""

    def test_get_model_default(self):
        """Test default model is returned when env var not set."""
        with patch.dict("os.environ", {}, clear=True):
            model = get_model()
            assert model == "gpt-4.1-nano"

    def test_get_model_from_env(self):
        """Test model from environment variable."""
        with patch.dict("os.environ", {"LLM_MODEL": "anthropic/claude-3-sonnet"}):
            model = get_model()
            assert model == "anthropic/claude-3-sonnet"

    def test_get_fallback_models_none(self):
        """Test fallback models returns None when not configured."""
        with patch.dict("os.environ", {}, clear=True):
            fallbacks = get_fallback_models()
            assert fallbacks is None

    def test_get_fallback_models_configured(self):
        """Test fallback models from environment variable."""
        with patch.dict("os.environ", {"LLM_FALLBACK_MODELS": "gpt-4, anthropic/claude-3"}):
            fallbacks = get_fallback_models()
            assert fallbacks == ["gpt-4", "anthropic/claude-3"]


class TestSendMessage:
    """Test send_message function with mocked LiteLLM."""

    def test_send_message_success(self, mock_litellm_completion):
        """Test successful message sending."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_user_message("Hello!")

        message = send_message(history.get_messages())

        mock_litellm_completion.assert_called_once()
        # send_message returns the message object, not full response
        assert message.content == "Hello! How can I help you today?"

    def test_send_message_with_tools(self, mock_litellm_with_tool_call):
        """Test send_message with tool calls in response."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_user_message("My name is John Doe")

        message = send_message(history.get_messages(), tools=[])

        # send_message returns the message object with tool_calls attribute
        assert message.tool_calls is not None
        assert len(message.tool_calls) == 1
        assert message.tool_calls[0].function.name == "collect_patient_info"

    def test_send_message_uses_custom_model(self, mock_litellm_completion):
        """Test that custom model parameter is used."""
        history = ConversationHistory(system_prompt="System prompt")
        history.add_user_message("Hello!")

        send_message(history.get_messages(), model="anthropic/claude-3-sonnet")

        call_kwargs = mock_litellm_completion.call_args[1]
        assert call_kwargs["model"] == "anthropic/claude-3-sonnet"
