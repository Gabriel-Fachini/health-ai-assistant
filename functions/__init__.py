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
)


# All available tools for OpenAI
ALL_TOOLS = [
    PATIENT_INFO_TOOL,
    INSURANCE_INFO_TOOL,
    CHIEF_COMPLAINT_TOOL,
    ADDRESS_INFO_TOOL,
    APPOINTMENT_INFO_TOOL,
    DISPLAY_DOCTORS_TOOL,
]


# Function handler registry - maps function names to handlers
# Each handler receives (arguments: dict, session: SessionContext) -> FunctionResult
FUNCTION_HANDLERS = {
    "collect_patient_info": handle_collect_patient_info,
    "collect_insurance_info": handle_collect_insurance_info,
    "collect_chief_complaint": handle_collect_chief_complaint,
    "collect_address_info": handle_collect_address_info,
    "collect_appointment_info": handle_collect_appointment_info,
    "display_available_doctors": handle_display_available_doctors,
}


__all__ = [
    "PATIENT_INFO_TOOL",
    "INSURANCE_INFO_TOOL",
    "CHIEF_COMPLAINT_TOOL",
    "ADDRESS_INFO_TOOL",
    "APPOINTMENT_INFO_TOOL",
    "DISPLAY_DOCTORS_TOOL",
    "ALL_TOOLS",
    "FUNCTION_HANDLERS",
    "get_available_doctors",
]
