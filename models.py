"""Data models for the health assistant."""

import logging
import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from viacep_lib import validate_cep_format

logger = logging.getLogger(__name__)


class Patient(BaseModel):
    """Patient information model with Pydantic validation."""

    model_config = ConfigDict(
        validate_assignment=True,  # Validate on field updates
        extra="forbid",  # Forbid extra fields not defined in the model
    )

    # Personal Information (Part 1)
    first_name: str | None = Field(None, description="Patient's first name")
    last_name: str | None = Field(None, description="Patient's last name")
    date_of_birth: str | None = Field(
        None, description="Patient's date of birth in YYYY-MM-DD format"
    )

    # Insurance Information (Part 2)
    payer_name: str | None = Field(None, description="Insurance payer name")
    insurance_id: str | None = Field(None, description="Insurance ID number")

    # Medical Information (Part 3)
    chief_complaint: str | None = Field(None, description="Chief complaint")

    # Demographics (Part 4)
    street: str | None = Field(None, description="Street address")
    city: str | None = Field(None, description="City")
    state: str | None = Field(None, description="State (2-letter abbreviation)")
    cep: str | None = Field(None, description="Brazilian ZIP code (CEP)")

    # Appointment Information (Part 5)
    provider_id: str | None = Field(None, description="Provider ID")
    appointment_datetime: str | None = Field(None, description="Appointment date and time")
    appointment_type: str | None = Field(None, description="Type of appointment")

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        """Validate name fields - accepts Unicode characters for international names."""
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        if len(value) < 2:
            raise ValueError("Name must be at least 2 characters")
        # Allows letters (including accented characters), spaces, hyphens, and apostrophes
        # \w in Python regex allows Unicode letters
        if not re.match(r"^[a-zA-ZÀ-ÿ\s\-']+$", value, re.UNICODE):
            raise ValueError("Name can only contain letters, spaces, hyphens, and apostrophes")
        return value

    @field_validator("date_of_birth")
    @classmethod
    def validate_date_of_birth(cls, value: str | None) -> str | None:
        """Validate date of birth format and range."""
        if value is None:
            return value
        value = value.strip()
        try:
            date = datetime.strptime(value, "%Y-%m-%d")
            # Check if date is not in the future
            if date > datetime.now():
                raise ValueError("Date of birth cannot be in the future")
            # Check if date is reasonable (not more than 150 years ago)
            if (datetime.now() - date).days > 150 * 365:
                raise ValueError("Date of birth cannot be more than 150 years ago")
            return value
        except ValueError as e:
            if "does not match format" in str(e):
                raise ValueError("Date of birth must be in YYYY-MM-DD format") from e
            raise

    @field_validator("cep")
    @classmethod
    def validate_cep(cls, value: str | None) -> str | None:
        """Validate Brazilian ZIP code (CEP) format."""
        return validate_cep_format(value)

    @field_validator("state")
    @classmethod
    def validate_state(cls, value: str | None) -> str | None:
        """Validate Brazilian state abbreviation (UF)."""
        if value is None:
            return value

        value = value.strip().upper()

        # Treat empty string as None
        if not value:
            return None

        # Valid Brazilian state codes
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

        if value not in valid_states:
            raise ValueError("State must be a valid 2-letter code (e.g., SP, RJ, MG)")

        return value

    @field_validator("insurance_id")
    @classmethod
    def validate_insurance_id(cls, value: str | None) -> str | None:
        """Validate insurance ID."""
        if value is None:
            return value
        value = value.strip()
        # Treat empty string as None, consistent with state validator
        if not value:
            return None
        return value

    def update(self, **kwargs) -> None:
        """Update patient information with provided fields.

        Args:
            **kwargs: Fields to update (e.g., first_name="John", last_name="Doe")

        Raises:
            ValidationError: If validation fails for any field or unknown fields are provided
        """
        # Pydantic's extra='forbid' and validate_assignment=True automatically handle
        # unknown field validation and field-level validation through setattr
        for key, value in kwargs.items():
            setattr(self, key, value)

    def get_full_name(self) -> str | None:
        """Get patient's full name.

        Returns:
            Full name as a string, or None if no name components are set
        """
        name_parts = [self.first_name, self.last_name]
        name_parts = [part for part in name_parts if part]
        return " ".join(name_parts) if name_parts else None

    def get_address(self) -> str | None:
        """Get patient's full address.

        Returns:
            Full address as a string, or None if no address components are set
        """
        if not any([self.street, self.city, self.state, self.cep]):
            return None

        parts = []
        if self.street:
            parts.append(self.street)

        city_state_cep = []
        if self.city:
            city_state_cep.append(self.city)
        if self.state:
            city_state_cep.append(self.state)
        if self.cep:
            city_state_cep.append(self.cep)

        if city_state_cep:
            parts.append(", ".join(city_state_cep))

        return ", ".join(parts)

    def to_dict(self) -> dict:
        """Convert patient data to dictionary.

        Returns:
            Dictionary with all patient fields (including None values)
        """
        return self.model_dump()

    def get_filled_fields(self) -> dict:
        """Get only the fields that have been filled in.

        Returns:
            Dictionary with only non-None patient fields
        """
        return {k: v for k, v in self.model_dump().items() if v is not None}

    def __repr__(self) -> str:
        """String representation of Patient."""
        filled = self.get_filled_fields()
        return f"Patient({', '.join(f'{k}={v!r}' for k, v in filled.items())})"
