"""Unit tests for Pydantic Patient model validation."""

import pytest
from pydantic import ValidationError

from models import Patient


class TestPatientNameValidation:
    """Test name field validation."""

    def test_valid_first_name(self, patient: Patient):
        """Test that valid first names are accepted."""
        patient.first_name = "John"
        assert patient.first_name == "John"

    def test_valid_name_with_accents(self, patient: Patient):
        """Test that names with accented characters are accepted."""
        patient.first_name = "José"
        patient.last_name = "García"
        assert patient.first_name == "José"
        assert patient.last_name == "García"

    def test_valid_name_with_hyphen(self, patient: Patient):
        """Test that hyphenated names are accepted."""
        patient.first_name = "Mary-Jane"
        assert patient.first_name == "Mary-Jane"

    def test_valid_name_with_apostrophe(self, patient: Patient):
        """Test that names with apostrophes are accepted."""
        patient.last_name = "O'Connor"
        assert patient.last_name == "O'Connor"

    def test_name_too_short(self, patient: Patient):
        """Test that single-character names are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.first_name = "J"
        assert "at least 2 characters" in str(exc_info.value)

    def test_name_with_numbers_rejected(self, patient: Patient):
        """Test that names with numbers are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.first_name = "John123"
        assert "only contain letters" in str(exc_info.value)

    def test_empty_name_rejected(self, patient: Patient):
        """Test that empty names are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.first_name = ""
        assert "cannot be empty" in str(exc_info.value)

    def test_whitespace_only_name_rejected(self, patient: Patient):
        """Test that whitespace-only names are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.first_name = "   "
        assert "cannot be empty" in str(exc_info.value)


class TestPatientDateOfBirthValidation:
    """Test date of birth validation."""

    def test_valid_date_of_birth(self, patient: Patient):
        """Test that valid dates are accepted."""
        patient.date_of_birth = "1990-05-15"
        assert patient.date_of_birth == "1990-05-15"

    def test_future_date_rejected(self, patient: Patient):
        """Test that future dates are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.date_of_birth = "2030-01-01"
        assert "cannot be in the future" in str(exc_info.value)

    def test_invalid_format_rejected(self, patient: Patient):
        """Test that invalid date formats are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.date_of_birth = "05/15/1990"
        assert "YYYY-MM-DD format" in str(exc_info.value)

    def test_ancient_date_rejected(self, patient: Patient):
        """Test that dates more than 150 years ago are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.date_of_birth = "1800-01-01"
        assert "more than 150 years" in str(exc_info.value)


class TestPatientCEPValidation:
    """Test Brazilian CEP (ZIP code) validation."""

    def test_valid_cep_with_hyphen(self, patient: Patient):
        """Test that CEP with hyphen is accepted and normalized."""
        patient.cep = "01310-100"
        assert patient.cep == "01310-100"

    def test_valid_cep_without_hyphen(self, patient: Patient):
        """Test that CEP without hyphen is accepted and formatted."""
        patient.cep = "01310100"
        assert patient.cep == "01310-100"

    def test_cep_with_spaces(self, patient: Patient):
        """Test that CEP with extra spaces is accepted."""
        patient.cep = "  01310-100  "
        assert patient.cep == "01310-100"

    def test_invalid_cep_length(self, patient: Patient):
        """Test that CEP with wrong length is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.cep = "0131"
        assert "8 digits" in str(exc_info.value)

    def test_cep_with_letters_rejected(self, patient: Patient):
        """Test that CEP with letters is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.cep = "0131ABC0"
        assert "8 digits" in str(exc_info.value)


class TestPatientStateValidation:
    """Test Brazilian state (UF) validation."""

    def test_valid_state(self, patient: Patient):
        """Test that valid state codes are accepted."""
        patient.state = "SP"
        assert patient.state == "SP"

    def test_lowercase_state_normalized(self, patient: Patient):
        """Test that lowercase state codes are normalized to uppercase."""
        patient.state = "rj"
        assert patient.state == "RJ"

    def test_invalid_state_rejected(self, patient: Patient):
        """Test that invalid state codes are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            patient.state = "XX"
        assert "valid 2-letter code" in str(exc_info.value)

    def test_all_valid_states(self, patient: Patient):
        """Test that all 27 Brazilian states are valid."""
        valid_states = [
            "AC",
            "AL",
            "AP",
            "AM",
            "BA",
            "CE",
            "DF",
            "ES",
            "GO",
            "MA",
            "MT",
            "MS",
            "MG",
            "PA",
            "PB",
            "PR",
            "PE",
            "PI",
            "RJ",
            "RN",
            "RS",
            "RO",
            "RR",
            "SC",
            "SP",
            "SE",
            "TO",
        ]
        for state in valid_states:
            patient.state = state
            assert patient.state == state


class TestPatientInsuranceValidation:
    """Test insurance field validation."""

    def test_valid_insurance_id(self, patient: Patient):
        """Test that valid insurance IDs are accepted."""
        patient.insurance_id = "BC123456"
        assert patient.insurance_id == "BC123456"

    def test_empty_insurance_id_becomes_none(self, patient: Patient):
        """Test that empty insurance ID is converted to None."""
        patient.insurance_id = ""
        assert patient.insurance_id is None

    def test_whitespace_insurance_id_becomes_none(self, patient: Patient):
        """Test that whitespace insurance ID is converted to None."""
        patient.insurance_id = "   "
        assert patient.insurance_id is None


class TestPatientUpdateMethod:
    """Test the Patient.update() method."""

    def test_update_single_field(self, patient: Patient):
        """Test updating a single field."""
        patient.update(first_name="Alice")
        assert patient.first_name == "Alice"

    def test_update_multiple_fields(self, patient: Patient):
        """Test updating multiple fields at once."""
        patient.update(first_name="Alice", last_name="Smith", date_of_birth="1985-03-20")
        assert patient.first_name == "Alice"
        assert patient.last_name == "Smith"
        assert patient.date_of_birth == "1985-03-20"

    def test_update_with_invalid_field_raises_error(self, patient: Patient):
        """Test that updating with invalid value raises ValidationError."""
        with pytest.raises(ValidationError):
            patient.update(first_name="X")  # Too short

    def test_update_with_unknown_field_raises_error(self, patient: Patient):
        """Test that updating with unknown field raises ValidationError."""
        with pytest.raises(ValidationError):
            patient.update(unknown_field="value")


class TestPatientHelperMethods:
    """Test Patient helper methods."""

    def test_get_full_name(self, patient_with_info: Patient):
        """Test get_full_name returns complete name."""
        assert patient_with_info.get_full_name() == "John Doe"

    def test_get_full_name_partial(self, patient: Patient):
        """Test get_full_name with only first name."""
        patient.first_name = "John"
        assert patient.get_full_name() == "John"

    def test_get_full_name_none(self, patient: Patient):
        """Test get_full_name returns None when no name set."""
        assert patient.get_full_name() is None
