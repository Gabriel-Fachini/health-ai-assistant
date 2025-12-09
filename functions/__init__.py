"""Function definitions and handlers for OpenAI function calling."""

from .patient_handlers import (
    PATIENT_INFO_TOOL,
    handle_collect_patient_info,
    INSURANCE_INFO_TOOL,
    handle_collect_insurance_info,
    CHIEF_COMPLAINT_TOOL,
    handle_collect_chief_complaint,
    ADDRESS_INFO_TOOL,
    handle_collect_address_info,
    patient,
)

__all__ = [
    "PATIENT_INFO_TOOL",
    "handle_collect_patient_info",
    "INSURANCE_INFO_TOOL",
    "handle_collect_insurance_info",
    "CHIEF_COMPLAINT_TOOL",
    "handle_collect_chief_complaint",
    "ADDRESS_INFO_TOOL",
    "handle_collect_address_info",
    "patient",
]
