"""Unit tests for patient handler functions with mocks."""

from functions.patient_handlers import (
    PatientInfoArgs,
    handle_collect_address_info,
    handle_collect_chief_complaint,
    handle_collect_insurance_info,
    handle_collect_patient_info,
    normalize_name,
    validate_function_args,
)
from session import ConversationStage, SessionContext


class TestValidateFunctionArgs:
    """Test the validate_function_args helper function."""

    def test_valid_patient_info_args(self):
        """Test validation of valid patient info arguments."""
        args = {"first_name": "John", "last_name": "Doe"}
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert error is None
        assert validated["first_name"] == "John"
        assert validated["last_name"] == "Doe"

    def test_invalid_patient_info_args(self):
        """Test validation of invalid patient info arguments."""
        args = {"first_name": "J"}  # Too short
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert validated is None
        assert "at least 2 characters" in error

    def test_empty_args_returns_empty_dict(self):
        """Test that empty args returns empty dict without error."""
        args = {}
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert error is None
        assert validated == {}

    def test_excludes_none_values(self):
        """Test that None values are excluded from result."""
        args = {"first_name": "John", "last_name": None}
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert error is None
        assert "last_name" not in validated


class TestNormalizeName:
    """Test the normalize_name helper function."""

    def test_normalize_lowercase(self):
        """Test normalizing lowercase name."""
        assert normalize_name("john") == "John"

    def test_normalize_uppercase(self):
        """Test normalizing uppercase name."""
        assert normalize_name("JOHN") == "John"

    def test_normalize_mixed_case(self):
        """Test normalizing mixed case name."""
        assert normalize_name("jOhN") == "John"

    def test_normalize_empty_string(self):
        """Test normalizing empty string."""
        assert normalize_name("") == ""


class TestHandleCollectPatientInfo:
    """Test handle_collect_patient_info handler."""

    def test_collect_patient_info_success(self, session_at_patient_info: SessionContext):
        """Test successful patient info collection."""
        args = {"first_name": "John", "last_name": "Doe", "date_of_birth": "1990-05-15"}
        result = handle_collect_patient_info(args, session_at_patient_info)

        assert result.success is True
        assert "Successfully saved" in result.message
        assert session_at_patient_info.patient.first_name == "John"
        assert session_at_patient_info.patient.last_name == "Doe"
        assert session_at_patient_info.patient.date_of_birth == "1990-05-15"

    def test_collect_patient_info_normalizes_names(self, session_at_patient_info: SessionContext):
        """Test that names are normalized (capitalized)."""
        args = {"first_name": "JOHN", "last_name": "doe"}
        result = handle_collect_patient_info(args, session_at_patient_info)

        assert result.success is True
        assert session_at_patient_info.patient.first_name == "John"
        assert session_at_patient_info.patient.last_name == "Doe"

    def test_collect_patient_info_wrong_stage(self, session: SessionContext):
        """Test that collecting patient info at GREETING stage fails."""
        args = {"first_name": "John"}
        result = handle_collect_patient_info(args, session)

        assert result.success is False
        assert "Cannot collect patient information" in result.message

    def test_collect_patient_info_validation_error(self, session_at_patient_info: SessionContext):
        """Test validation error for invalid name."""
        args = {"first_name": "J"}  # Too short
        result = handle_collect_patient_info(args, session_at_patient_info)

        assert result.success is False
        assert "Validation error" in result.message

    def test_collect_patient_info_empty_args(self, session_at_patient_info: SessionContext):
        """Test that empty args returns failure."""
        args: dict[str, str] = {}
        result = handle_collect_patient_info(args, session_at_patient_info)

        assert result.success is False
        assert "No fields provided" in result.message

    def test_collect_patient_info_advances_stage_when_complete(
        self, session_at_patient_info: SessionContext
    ):
        """Test that stage advances when all patient info is complete."""
        args = {"first_name": "John", "last_name": "Doe", "date_of_birth": "1990-05-15"}
        handle_collect_patient_info(args, session_at_patient_info)

        # Stage should advance to INSURANCE
        assert session_at_patient_info.stage == ConversationStage.INSURANCE


class TestHandleCollectInsuranceInfo:
    """Test handle_collect_insurance_info handler."""

    def test_collect_insurance_info_success(self, session_at_insurance: SessionContext):
        """Test successful insurance info collection."""
        args = {"payer_name": "Blue Cross", "insurance_id": "BC123456"}
        result = handle_collect_insurance_info(args, session_at_insurance)

        assert result.success is True
        assert "Successfully saved" in result.message
        assert session_at_insurance.patient.payer_name == "Blue Cross"
        assert session_at_insurance.patient.insurance_id == "BC123456"

    def test_collect_insurance_info_wrong_stage(self, session_at_patient_info: SessionContext):
        """Test that collecting insurance at PATIENT_INFO stage fails."""
        args = {"payer_name": "Blue Cross"}
        result = handle_collect_insurance_info(args, session_at_patient_info)

        assert result.success is False
        assert "Cannot collect insurance information" in result.message

    def test_collect_insurance_info_advances_stage_when_complete(
        self, session_at_insurance: SessionContext
    ):
        """Test that stage advances when insurance is complete."""
        args = {"payer_name": "Blue Cross"}
        handle_collect_insurance_info(args, session_at_insurance)

        # Stage should advance to COMPLAINT
        assert session_at_insurance.stage == ConversationStage.COMPLAINT


class TestHandleCollectChiefComplaint:
    """Test handle_collect_chief_complaint handler."""

    def test_collect_chief_complaint_success(self, session_at_complaint: SessionContext):
        """Test successful chief complaint collection."""
        args = {"chief_complaint": "Persistent headaches for two weeks"}
        result = handle_collect_chief_complaint(args, session_at_complaint)

        assert result.success is True
        assert "Thank you for sharing" in result.message
        assert session_at_complaint.patient.chief_complaint == "Persistent headaches for two weeks"

    def test_collect_chief_complaint_wrong_stage(self, session_at_insurance: SessionContext):
        """Test that collecting complaint at INSURANCE stage fails."""
        args = {"chief_complaint": "Headaches"}
        result = handle_collect_chief_complaint(args, session_at_insurance)

        assert result.success is False
        assert "Cannot collect chief complaint" in result.message


class TestHandleCollectAddressInfo:
    """Test handle_collect_address_info handler with mocked ViaCEP."""

    def test_collect_address_info_success(self, session_at_address: SessionContext):
        """Test successful address info collection."""
        args = {
            "street": "Avenida Paulista, 1000",
            "city": "São Paulo",
            "state": "SP",
            "cep": "01310-100",
        }
        result = handle_collect_address_info(args, session_at_address)

        assert result.success is True
        assert "Address information saved" in result.message
        assert session_at_address.patient.street == "Avenida Paulista, 1000"
        assert session_at_address.patient.city == "São Paulo"
        assert session_at_address.patient.state == "SP"
        assert session_at_address.patient.cep == "01310-100"

    def test_collect_address_info_wrong_stage(self, session_at_complaint: SessionContext):
        """Test that collecting address at COMPLAINT stage fails."""
        args = {"street": "Rua Test, 123"}
        result = handle_collect_address_info(args, session_at_complaint)

        assert result.success is False
        assert "Cannot collect address information" in result.message

    def test_collect_address_info_with_viacep_lookup(
        self,
        session_at_address: SessionContext,
        mock_viacep,
        mock_extrair_dados_endereco,
        mock_show_loading,
    ):
        """Test address collection with ViaCEP lookup when only CEP is provided."""
        args = {"cep": "01310-100"}
        result = handle_collect_address_info(args, session_at_address)

        assert result.success is True
        mock_viacep.assert_called_once_with("01310-100")
        mock_extrair_dados_endereco.assert_called_once()
        mock_show_loading.assert_called()

    def test_collect_address_info_viacep_not_found(
        self, session_at_address: SessionContext, mock_viacep_not_found, mock_show_loading
    ):
        """Test address collection when CEP is not found."""
        args = {"cep": "00000-000"}
        result = handle_collect_address_info(args, session_at_address)

        assert result.success is False
        assert "Could not look up ZIP code" in result.message

    def test_collect_address_info_invalid_cep(self, session_at_address: SessionContext):
        """Test address collection with invalid CEP format."""
        args = {"cep": "123"}  # Invalid length
        result = handle_collect_address_info(args, session_at_address)

        assert result.success is False
        assert "Validation error" in result.message

    def test_collect_address_info_invalid_state(self, session_at_address: SessionContext):
        """Test address collection with invalid state code."""
        args = {"state": "XX"}  # Invalid state
        result = handle_collect_address_info(args, session_at_address)

        assert result.success is False
        assert "Validation error" in result.message

    def test_collect_address_triggers_doctor_display(self, session_at_address: SessionContext):
        """Test that completing address triggers doctor display."""
        args = {
            "street": "Avenida Paulista, 1000",
            "city": "São Paulo",
            "state": "SP",
            "cep": "01310-100",
        }
        result = handle_collect_address_info(args, session_at_address)

        assert result.trigger_action == "display_doctors"
        assert session_at_address.stage == ConversationStage.SCHEDULING

    def test_collect_partial_address_no_trigger(self, session_at_address: SessionContext):
        """Test that partial address does not trigger doctor display."""
        args = {"street": "Avenida Paulista, 1000"}  # Only street
        result = handle_collect_address_info(args, session_at_address)

        assert result.success is True
        assert result.trigger_action is None
        assert session_at_address.stage == ConversationStage.ADDRESS  # Stage not advanced
