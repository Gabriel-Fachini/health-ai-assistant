"""Data models for the health assistant."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class Patient:
    """Patient information model."""
    
    def __init__(self):
        # Personal Information (Part 1)
        self.first_name: Optional[str] = None
        self.last_name: Optional[str] = None
        self.date_of_birth: Optional[str] = None
        
        # Insurance Information (Part 2)
        self.payer_name: Optional[str] = None
        self.insurance_id: Optional[str] = None
        
        # Medical Information (Part 3)
        self.chief_complaint: Optional[str] = None
        
        # Demographics (Part 4)
        self.street: Optional[str] = None
        self.city: Optional[str] = None
        self.state: Optional[str] = None
        self.zip_code: Optional[str] = None
        
        # Appointment Information (Part 5)
        self.provider_id: Optional[str] = None
        self.appointment_datetime: Optional[str] = None
        self.appointment_type: Optional[str] = None
    
    def update(self, **kwargs) -> None:
        """Update patient information with provided fields.
        
        Args:
            **kwargs: Fields to update (e.g., first_name="John", last_name="Doe")
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def get_full_name(self) -> Optional[str]:
        """Get patient's full name.
        
        Returns:
            Full name as a string, or None if no name components are set
        """
        name_parts = [self.first_name, self.last_name]
        name_parts = [part for part in name_parts if part]
        return " ".join(name_parts) if name_parts else None
    
    def get_address(self) -> Optional[str]:
        """Get patient's full address.
        
        Returns:
            Full address as a string, or None if no address components are set
        """
        if not any([self.street, self.city, self.state, self.zip_code]):
            return None
        
        parts = []
        if self.street:
            parts.append(self.street)
        
        city_state_zip = []
        if self.city:
            city_state_zip.append(self.city)
        if self.state:
            city_state_zip.append(self.state)
        if self.zip_code:
            city_state_zip.append(self.zip_code)
        
        if city_state_zip:
            parts.append(", ".join(city_state_zip))
        
        return ", ".join(parts)
    
    def to_dict(self) -> dict:
        """Convert patient data to dictionary.
        
        Returns:
            Dictionary with all patient fields (including None values)
        """
        return {
            # Personal Information
            "first_name": self.first_name,
            "last_name": self.last_name,
            "date_of_birth": self.date_of_birth,
            # Insurance Information
            "payer_name": self.payer_name,
            "insurance_id": self.insurance_id,
            # Medical Information
            "chief_complaint": self.chief_complaint,
            # Demographics
            "street": self.street,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            # Appointment Information
            "provider_id": self.provider_id,
            "appointment_datetime": self.appointment_datetime,
            "appointment_type": self.appointment_type,
        }
    
    def get_filled_fields(self) -> dict:
        """Get only the fields that have been filled in.
        
        Returns:
            Dictionary with only non-None patient fields
        """
        return {k: v for k, v in self.to_dict().items() if v is not None}
    
    def __repr__(self) -> str:
        """String representation of Patient."""
        filled = self.get_filled_fields()
        return f"Patient({', '.join(f'{k}={v!r}' for k, v in filled.items())})"
