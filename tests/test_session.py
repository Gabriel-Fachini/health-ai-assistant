"""Unit tests for SessionContext and ConversationStage."""

from session import ConversationStage, FunctionResult, SessionContext


class TestConversationStage:
    """Test ConversationStage enum and stage progression."""

    def test_stages_order(self):
        """Test that stages are in correct order."""
        stages = ConversationStage._get_stages_order()
        expected = [
            ConversationStage.GREETING,
            ConversationStage.PATIENT_INFO,
            ConversationStage.INSURANCE,
            ConversationStage.COMPLAINT,
            ConversationStage.ADDRESS,
            ConversationStage.SCHEDULING,
            ConversationStage.CONFIRMATION,
        ]
        assert stages == expected

    def test_next_stage_from_greeting(self):
        """Test next_stage from GREETING returns PATIENT_INFO."""
        assert ConversationStage.GREETING.next_stage() == ConversationStage.PATIENT_INFO

    def test_next_stage_from_scheduling(self):
        """Test next_stage from SCHEDULING returns CONFIRMATION."""
        assert ConversationStage.SCHEDULING.next_stage() == ConversationStage.CONFIRMATION

    def test_next_stage_from_confirmation_is_none(self):
        """Test next_stage from CONFIRMATION returns None (last stage)."""
        assert ConversationStage.CONFIRMATION.next_stage() is None

    def test_can_advance_to_next(self):
        """Test can_advance_to returns True for next stage."""
        assert ConversationStage.GREETING.can_advance_to(ConversationStage.PATIENT_INFO)

    def test_cannot_skip_stages(self):
        """Test can_advance_to returns False when skipping stages."""
        assert not ConversationStage.GREETING.can_advance_to(ConversationStage.INSURANCE)

    def test_cannot_go_backwards(self):
        """Test can_advance_to returns False when going backwards."""
        assert not ConversationStage.INSURANCE.can_advance_to(ConversationStage.PATIENT_INFO)


class TestSessionContext:
    """Test SessionContext initialization and methods."""

    def test_session_initializes_at_greeting(self, session: SessionContext):
        """Test that new session starts at GREETING stage."""
        assert session.stage == ConversationStage.GREETING

    def test_session_has_empty_patient(self, session: SessionContext):
        """Test that new session has an empty Patient."""
        assert session.patient.first_name is None
        assert session.patient.last_name is None

    def test_session_has_conversation_history(self, session: SessionContext):
        """Test that session has conversation history initialized."""
        assert session.conversation is not None
        # System prompt should be the first message
        assert len(session.conversation.messages) >= 1

    def test_advance_stage_valid(self, session: SessionContext):
        """Test advancing to the next valid stage."""
        result = session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
        assert result is True
        assert session.stage == ConversationStage.PATIENT_INFO

    def test_advance_stage_skip_fails(self, session: SessionContext):
        """Test that skipping stages fails."""
        # Cannot skip from GREETING directly to INSURANCE
        result = session.advance_stage(ConversationStage.INSURANCE, force=False)
        assert result is False
        assert session.stage == ConversationStage.GREETING

    def test_advance_stage_sequential_with_force(self, session: SessionContext):
        """Test that force=True allows advancing without completing current stage."""
        # First advance to PATIENT_INFO (sequential)
        result = session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
        assert result is True
        assert session.stage == ConversationStage.PATIENT_INFO

        # Then advance to INSURANCE (sequential, but data not complete - force bypasses)
        result = session.advance_stage(ConversationStage.INSURANCE, force=True)
        assert result is True
        assert session.stage == ConversationStage.INSURANCE

    def test_reset_session(self, session_at_scheduling: SessionContext):
        """Test that reset() returns session to initial state."""
        session_at_scheduling.reset()
        assert session_at_scheduling.stage == ConversationStage.GREETING
        assert session_at_scheduling.patient.first_name is None
        assert session_at_scheduling.appointment_selected is False


class TestFunctionResult:
    """Test FunctionResult dataclass."""

    def test_function_result_defaults(self):
        """Test FunctionResult default values."""
        result = FunctionResult(message="Test message")
        assert result.message == "Test message"
        assert result.success is True
        assert result.trigger_action is None
        assert result.data == {}

    def test_function_result_with_data(self):
        """Test FunctionResult with all fields set."""
        result = FunctionResult(
            message="Saved data",
            success=True,
            trigger_action="display_doctors",
            data={"first_name": "John"},
        )
        assert result.message == "Saved data"
        assert result.trigger_action == "display_doctors"
        assert result.data == {"first_name": "John"}

    def test_function_result_failure(self):
        """Test FunctionResult for failure case."""
        result = FunctionResult(message="Validation failed", success=False)
        assert result.success is False
