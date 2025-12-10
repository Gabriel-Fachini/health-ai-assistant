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
    APPOINTMENT_INFO_TOOL,
    handle_collect_appointment_info,
    DISPLAY_DOCTORS_TOOL,
    handle_display_available_doctors,
    get_available_doctors,
    patient,
    appointment_already_selected,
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
    "APPOINTMENT_INFO_TOOL",
    "handle_collect_appointment_info",
    "DISPLAY_DOCTORS_TOOL",
    "handle_display_available_doctors",
    "get_available_doctors",
    "patient",
    "appointment_already_selected",
]
