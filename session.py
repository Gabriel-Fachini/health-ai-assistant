"""Session context and data models for the health AI assistant."""

import logging
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
from models import Patient
from llm_client import ConversationHistory

logger = logging.getLogger(__name__)


class ConversationStage(Enum):
    """Enum representing the stages of the appointment scheduling conversation.
    
    Enforces a strict linear progression through the conversation flow:
    GREETING → PATIENT_INFO → INSURANCE → COMPLAINT → ADDRESS → SCHEDULING → CONFIRMATION
    """
    GREETING = "greeting"
    PATIENT_INFO = "patient_info"
    INSURANCE = "insurance"
    COMPLAINT = "complaint"
    ADDRESS = "address"
    SCHEDULING = "scheduling"
    CONFIRMATION = "confirmation"
    
    def next_stage(self) -> Optional['ConversationStage']:
        """Return the next stage in the conversation flow."""
        stages_order = [
            ConversationStage.GREETING,
            ConversationStage.PATIENT_INFO,
            ConversationStage.INSURANCE,
            ConversationStage.COMPLAINT,
            ConversationStage.ADDRESS,
            ConversationStage.SCHEDULING,
            ConversationStage.CONFIRMATION,
        ]
        current_index = stages_order.index(self)
        if current_index < len(stages_order) - 1:
            return stages_order[current_index + 1]
        return None
    
    def can_advance_to(self, target: 'ConversationStage') -> bool:
        """Check if we can advance to the target stage."""
        stages_order = [
            ConversationStage.GREETING,
            ConversationStage.PATIENT_INFO,
            ConversationStage.INSURANCE,
            ConversationStage.COMPLAINT,
            ConversationStage.ADDRESS,
            ConversationStage.SCHEDULING,
            ConversationStage.CONFIRMATION,
        ]
        current_index = stages_order.index(self)
        target_index = stages_order.index(target)
        return target_index == current_index + 1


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
        self.stage = ConversationStage.GREETING
        logger.info(f"Session initialized at stage: {self.stage.value}")
    
    def reset(self) -> None:
        """Reset session to initial state."""
        self.patient = Patient()
        self.appointment_selected = False
        self.conversation = ConversationHistory(system_prompt=self.conversation.messages[0]["content"])
        self.stage = ConversationStage.GREETING
        logger.info("Session reset to GREETING stage")
    
    def advance_stage(self, target_stage: ConversationStage, force: bool = False) -> bool:
        """Attempt to advance to the target stage.
        
        By default, this method enforces that the current stage is complete before
        allowing advancement. Use force=True only in special cases like tests or
        explicit override paths.
        
        Args:
            target_stage: The stage to advance to
            force: If True, skip the stage completion check (use sparingly)
            
        Returns:
            True if stage was advanced, False if not allowed
        """
        # Check sequential order first
        if not self.stage.can_advance_to(target_stage):
            logger.warning(f"Cannot advance from {self.stage.value} to {target_stage.value} - not sequential")
            return False
        
        # Check stage completion (GREETING is always complete, so this check is safe)
        if not force and not self.is_stage_complete():
            missing = self.get_missing_fields()
            logger.warning(
                f"Cannot advance from {self.stage.value} to {target_stage.value} - "
                f"current stage incomplete. Missing fields: {missing}"
            )
            return False
        
        old_stage = self.stage
        self.stage = target_stage
        logger.info(f"Stage advanced: {old_stage.value} → {target_stage.value}")
        return True
    
    def is_stage_complete(self) -> bool:
        """Check if the current stage has all required data.
        
        Returns:
            True if current stage is complete, False otherwise
        """
        if self.stage == ConversationStage.GREETING:
            return True  # Greeting is always complete after initial message
        
        elif self.stage == ConversationStage.PATIENT_INFO:
            # Require first name, last name, and date of birth
            return bool(
                self.patient.first_name and 
                self.patient.last_name and 
                self.patient.date_of_birth
            )
        
        elif self.stage == ConversationStage.INSURANCE:
            # Require payer name (insurance_id is optional)
            return bool(self.patient.payer_name)
        
        elif self.stage == ConversationStage.COMPLAINT:
            # Require chief complaint
            return bool(self.patient.chief_complaint)
        
        elif self.stage == ConversationStage.ADDRESS:
            # Require all address fields
            return bool(
                self.patient.street and 
                self.patient.city and 
                self.patient.state and 
                self.patient.cep
            )
        
        elif self.stage == ConversationStage.SCHEDULING:
            # Require appointment details
            return bool(
                self.patient.provider_id and 
                self.patient.appointment_datetime
            )
        
        elif self.stage == ConversationStage.CONFIRMATION:
            # Confirmation is complete once we reach it
            return True
        
        return False
    
    def get_missing_fields(self) -> list[str]:
        """Get list of missing required fields for the current stage.
        
        Returns:
            List of field names that are missing
        """
        missing = []
        
        if self.stage == ConversationStage.PATIENT_INFO:
            if not self.patient.first_name:
                missing.append("first_name")
            if not self.patient.last_name:
                missing.append("last_name")
            if not self.patient.date_of_birth:
                missing.append("date_of_birth")
        
        elif self.stage == ConversationStage.INSURANCE:
            if not self.patient.payer_name:
                missing.append("payer_name")
        
        elif self.stage == ConversationStage.COMPLAINT:
            if not self.patient.chief_complaint:
                missing.append("chief_complaint")
        
        elif self.stage == ConversationStage.ADDRESS:
            if not self.patient.street:
                missing.append("street")
            if not self.patient.city:
                missing.append("city")
            if not self.patient.state:
                missing.append("state")
            if not self.patient.cep:
                missing.append("cep")
        
        elif self.stage == ConversationStage.SCHEDULING:
            if not self.patient.provider_id:
                missing.append("provider_id")
            if not self.patient.appointment_datetime:
                missing.append("appointment_datetime")
        
        return missing
