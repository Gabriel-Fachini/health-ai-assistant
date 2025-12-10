"""Session context and data models for the health AI assistant."""

import logging
from dataclasses import dataclass, field
from typing import Optional
from models import Patient
from openai_lib import ConversationHistory

logger = logging.getLogger(__name__)


@dataclass
class FunctionResult:
    """Result from executing a handler function."""
    message: str
    trigger_action: Optional[str] = None
    success: bool = True
    data: dict = field(default_factory=dict)


class SessionContext:
    """Encapsulates session state and conversation history."""
    
    def __init__(self, system_prompt: str):
        """Initialize session context.
        
        Args:
            system_prompt: System prompt for the AI assistant
        """
        self.patient = Patient()
        self.appointment_selected = False
        self.conversation = ConversationHistory(system_prompt=system_prompt)
    
    def reset(self) -> None:
        """Reset session to initial state."""
        self.patient = Patient()
        self.appointment_selected = False
        self.conversation = ConversationHistory(system_prompt=self.conversation.messages[0]["content"])
