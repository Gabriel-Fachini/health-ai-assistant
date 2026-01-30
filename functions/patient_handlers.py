"""Patient information collection functions and handlers."""

import logging
from typing import Optional
from pydantic import BaseModel, ValidationError, field_validator
import re
from mock_data import MOCK_DOCTORS
from viacep_lib import consultar_cep, extrair_dados_endereco, validate_cep_format
from ui import show_loading
from session import SessionContext, FunctionResult, ConversationStage

logger = logging.getLogger(__name__)


# ============================================================
# PYDANTIC MODELS FOR FUNCTION ARGUMENT VALIDATION
# ============================================================

class PatientInfoArgs(BaseModel):
    """Validation model for patient information arguments."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    
    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        """Validate name fields - accepts Unicode characters for international names."""
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        if len(value) < 2:
            raise ValueError("Name must be at least 2 characters")
        # Allows letters (including accented characters), spaces, hyphens, and apostrophes
        if not re.match(r"^[a-zA-ZÀ-ÿ\s\-']+$", value, re.UNICODE):
            raise ValueError("Name can only contain letters, spaces, hyphens, and apostrophes")
        return value


class InsuranceInfoArgs(BaseModel):
    """Validation model for insurance information arguments."""
    payer_name: Optional[str] = None
    insurance_id: Optional[str] = None
    
    @field_validator("insurance_id")
    @classmethod
    def validate_insurance_id(cls, value: Optional[str]) -> Optional[str]:
        """Validate insurance ID - treats empty strings as None."""
        if value is None:
            return value
        value = value.strip()
        # Treat empty string as None, consistent with state validator
        if not value:
            return None
        return value


class ChiefComplaintArgs(BaseModel):
    """Validation model for chief complaint arguments."""
    chief_complaint: Optional[str] = None


class AddressInfoArgs(BaseModel):
    """Validation model for address information arguments."""
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    cep: Optional[str] = None
    
    @field_validator("cep")
    @classmethod
    def validate_cep(cls, value: Optional[str]) -> Optional[str]:
        """Validate Brazilian ZIP code (CEP) format."""
        return validate_cep_format(value)
    
    @field_validator("state")
    @classmethod
    def validate_state(cls, value: Optional[str]) -> Optional[str]:
        """Validate Brazilian state abbreviation (UF)."""
        if value is None:
            return value
        
        value = value.strip().upper()
        
        # Treat empty string as None
        if not value:
            return None
        
        # Valid Brazilian state codes
        valid_states = [
            "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
            "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN",
            "RS", "RO", "RR", "SC", "SP", "SE", "TO"
        ]
        
        if value not in valid_states:
            raise ValueError(f"State must be a valid 2-letter code (e.g., SP, RJ, MG)")
        
        return value


class AppointmentInfoArgs(BaseModel):
    """Validation model for appointment information arguments."""
    provider_id: Optional[str] = None
    appointment_datetime: Optional[str] = None
    appointment_type: Optional[str] = None


def normalize_name(name: str) -> str:
    """Normalize a name by converting to lowercase and capitalizing first letter.
    
    Args:
        name: The name to normalize
        
    Returns:
        Normalized name with only first letter capitalized
    """
    if not name:
        return name
    return name.lower().capitalize()


# ============================================================
# VALIDATION WRAPPER FOR FUNCTION HANDLERS
# ============================================================

def validate_function_args(args: dict, model_class: type[BaseModel]) -> tuple[Optional[dict], Optional[str]]:
    """Validate function arguments using a Pydantic model.
    
    Args:
        args: Dictionary of function arguments
        model_class: Pydantic model class for validation
        
    Returns:
        Tuple of (validated_args_dict, error_message)
        If validation succeeds, error_message is None
        If validation fails, returns None instead of validated data to prevent accidental use
    """
    try:
        validated = model_class(**args)
        return validated.model_dump(exclude_none=True), None
    except ValidationError as e:
        error_messages = []
        for error in e.errors():
            field = error["loc"][0] if error["loc"] else "unknown"
            msg = error["msg"]
            error_messages.append(f"{field}: {msg}")
        error_str = "; ".join(error_messages)
        logger.warning(f"Validation error: {error_str}")
        # On validation failure, return None to make the failure case explicit
        return None, f"Validation error: {error_str}"


# ============================================================
# PATIENT INFORMATION TOOL (Stage 1: Name & Birth Date)
# ============================================================

PATIENT_INFO_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_patient_info",
        "description": "Collect patient's personal information including full name and date of birth. Call this function when you have any patient information to store, even if partial.",
        "parameters": {
            "type": "object",
            "properties": {
                "first_name": {
                    "type": "string",
                    "description": "Patient's first name"
                },
                "last_name": {
                    "type": "string",
                    "description": "Patient's last name"
                },
                "date_of_birth": {
                    "type": "string",
                    "description": "Patient's date of birth in YYYY-MM-DD format"
                }
            },
            "required": []
        }
    }
}


def handle_collect_patient_info(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_patient_info function call and update patient.
    
    Args:
        arguments: Dictionary containing patient information fields
        session: SessionContext instance containing patient data
        
    Returns:
        FunctionResult with confirmation message
    """
    # Guard: Ensure we're at the PATIENT_INFO stage
    if session.stage != ConversationStage.PATIENT_INFO:
        logger.warning(
            f"Attempted to collect patient info at stage {session.stage.value}, "
            f"expected PATIENT_INFO stage"
        )
        return FunctionResult(
            message="Cannot collect patient information at this time. "
                    "Please follow the conversation flow.",
            success=False,
            data=arguments
        )
    
    # Validate arguments
    validated_args, error = validate_function_args(arguments, PatientInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save patient information: {error}",
            success=False,
            data=arguments
        )
    
    # Check if any fields were provided
    if validated_args is None or not validated_args:
        return FunctionResult(
            message="No fields provided to save",
            success=False,
            data=arguments
        )
    
    # Normalize first and last names
    if "first_name" in validated_args and validated_args["first_name"]:
        validated_args["first_name"] = normalize_name(validated_args["first_name"])
    if "last_name" in validated_args and validated_args["last_name"]:
        validated_args["last_name"] = normalize_name(validated_args["last_name"])
    
    # Update patient with new data
    try:
        session.patient.update(**validated_args)
    except ValidationError as e:
        error_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
        return FunctionResult(
            message=f"Could not save patient information: {error_msg}",
            success=False,
            data=arguments
        )
    
    # Return confirmation with what was collected
    collected_fields = list(validated_args.keys())
    message = f"Successfully saved: {', '.join(collected_fields)}"
    logger.info(f"Patient info updated: {collected_fields}")
    
    # Advance stage if all patient info is complete
    if session.is_stage_complete():
        session.advance_stage(ConversationStage.INSURANCE)
        logger.info("Patient info stage complete, advanced to INSURANCE")
    
    return FunctionResult(message=message, success=True, data=validated_args)


# ============================================================
# INSURANCE INFORMATION TOOL (Stage 2: Payer & Insurance ID)
# ============================================================

INSURANCE_INFO_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_insurance_info",
        "description": "Collect patient's insurance information including payer name and insurance ID. Insurance ID is optional. If the patient says they will pay by themselves or self-pay, use the patient's full name (first and last name) as the payer_name instead of 'myself' or 'self-pay'.",
        "parameters": {
            "type": "object",
            "properties": {
                "payer_name": {
                    "type": "string",
                    "description": "Name of the insurance payer/company (e.g., Blue Cross, Aetna, Medicare). If self-pay, this should be the patient's full name."
                },
                "insurance_id": {
                    "type": "string",
                    "description": "Insurance ID or member number (optional)"
                }
            },
            "required": []
        }
    }
}


def handle_collect_insurance_info(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_insurance_info function call and update patient.
    
    Args:
        arguments: Dictionary containing insurance information fields
        session: SessionContext instance containing patient data
        
    Returns:
        FunctionResult with confirmation message
    """
    # Guard: Ensure we're at the INSURANCE stage
    if session.stage != ConversationStage.INSURANCE:
        logger.warning(
            f"Attempted to collect insurance info at stage {session.stage.value}, "
            f"expected INSURANCE stage"
        )
        return FunctionResult(
            message="Cannot collect insurance information at this time. "
                    "Please complete patient information first.",
            success=False,
            data=arguments
        )
    
    # Validate arguments
    validated_args, error = validate_function_args(arguments, InsuranceInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save insurance information: {error}",
            success=False,
            data=arguments
        )
    
    # Check if any fields were provided
    if validated_args is None or not validated_args:
        return FunctionResult(
            message="No fields provided to save",
            success=False,
            data=arguments
        )
    
    # Update patient with new data
    try:
        session.patient.update(**validated_args)
    except ValidationError as e:
        error_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
        return FunctionResult(
            message=f"Could not save insurance information: {error_msg}",
            success=False,
            data=arguments
        )
    
    # Return confirmation with what was collected
    collected_fields = list(validated_args.keys())
    message = f"Successfully saved: {', '.join(collected_fields)}"
    logger.info(f"Insurance info updated: {collected_fields}")
    
    # Advance stage if insurance info is complete
    if session.is_stage_complete():
        session.advance_stage(ConversationStage.COMPLAINT)
        logger.info("Insurance info stage complete, advanced to COMPLAINT")
    
    return FunctionResult(message=message, success=True, data=validated_args)


# ============================================================
# CHIEF COMPLAINT TOOL (Stage 3: Reason for Visit)
# ============================================================

CHIEF_COMPLAINT_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_chief_complaint",
        "description": "Collect the patient's chief complaint or reason for visit. This is the primary medical reason why the patient is seeking care. Be empathetic and listen carefully to what the patient describes as their main concern.",
        "parameters": {
            "type": "object",
            "properties": {
                "chief_complaint": {
                    "type": "string",
                    "description": "Patient's chief complaint or reason for visit (e.g., 'persistent headaches', 'chest pain', 'annual check-up')"
                }
            },
            "required": []
        }
    }
}


def handle_collect_chief_complaint(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_chief_complaint function call and update patient.
    
    Args:
        arguments: Dictionary containing chief complaint information
        session: SessionContext instance containing patient data
        
    Returns:
        FunctionResult with empathetic confirmation message
    """
    # Guard: Ensure we're at the COMPLAINT stage
    if session.stage != ConversationStage.COMPLAINT:
        logger.warning(
            f"Attempted to collect chief complaint at stage {session.stage.value}, "
            f"expected COMPLAINT stage"
        )
        return FunctionResult(
            message="Cannot collect chief complaint at this time. "
                    "Please complete the previous steps first.",
            success=False,
            data=arguments
        )
    
    # Validate arguments
    validated_args, error = validate_function_args(arguments, ChiefComplaintArgs)
    if error:
        return FunctionResult(
            message=f"Could not save chief complaint: {error}",
            success=False,
            data=arguments
        )
    
    # Check if any fields were provided
    if validated_args is None or not validated_args:
        return FunctionResult(
            message="No fields provided to save",
            success=False,
            data=arguments
        )
    
    # Update patient with new data
    try:
        session.patient.update(**validated_args)
    except ValidationError as e:
        error_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
        return FunctionResult(
            message=f"Could not save chief complaint: {error_msg}",
            success=False,
            data=arguments
        )
    
    # Return confirmation with empathetic response
    if "chief_complaint" in validated_args and validated_args["chief_complaint"]:
        message = f"Thank you for sharing. I've noted your concern: {validated_args['chief_complaint']}. Let me gather some more information to help you better."
    else:
        message = "I've saved your information."
    
    logger.info(f"Chief complaint updated: {validated_args.get('chief_complaint', 'N/A')}")
    
    # Advance stage if chief complaint is complete
    if session.is_stage_complete():
        session.advance_stage(ConversationStage.ADDRESS)
        logger.info("Chief complaint stage complete, advanced to ADDRESS")
    
    return FunctionResult(message=message, success=True, data=validated_args)


# ============================================================
# ADDRESS INFORMATION TOOL (Stage 4: Address Details)
# ============================================================

ADDRESS_INFO_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_address_info",
        "description": "Collect patient's address information including street, city, state, and ZIP/CEP code. You MUST collect ALL four fields (street, city, state, and ZIP/CEP) from the patient. For Brazilian addresses, the state should be the 2-letter abbreviation (e.g., 'SP', 'RJ', 'MG'). The CEP should have 8 digits and can be provided with or without a hyphen (e.g., '01310-100' or '01310100').",
        "parameters": {
            "type": "object",
            "properties": {
                "street": {
                    "type": "string",
                    "description": "Patient's street address (e.g., 'Rua das Flores, 123' or 'Avenida Paulista, 1000 Apt 5B') - REQUIRED"
                },
                "city": {
                    "type": "string",
                    "description": "Patient's city (e.g., 'São Paulo', 'Rio de Janeiro', 'Belo Horizonte') - REQUIRED"
                },
                "state": {
                    "type": "string",
                    "description": "Patient's state (2-letter state abbreviation, e.g., 'SP', 'RJ', 'MG') - REQUIRED"
                },
                "cep": {
                    "type": "string",
                    "description": "Brazilian ZIP code/CEP (8 digits, e.g., '01310-100' or '01310100') - REQUIRED. If only the CEP is provided, other fields can be auto-completed."
                }
            },
            "required": []
        }
    }
}


def handle_collect_address_info(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_address_info function call and update patient.
    
    Integrated with ViaCEP to auto-complete Brazilian addresses when CEP is provided.
    
    Args:
        arguments: Dictionary containing address information fields (any can be partial)
        session: SessionContext instance containing patient data
        
    Returns:
        FunctionResult with address confirmation and optional trigger to display doctors
    """
    # Guard: Ensure we're at the ADDRESS stage
    if session.stage != ConversationStage.ADDRESS:
        logger.warning(
            f"Attempted to collect address info at stage {session.stage.value}, "
            f"expected ADDRESS stage"
        )
        return FunctionResult(
            message="Cannot collect address information at this time. "
                    "Please complete the previous steps first.",
            success=False,
            data=arguments
        )
    
    # Validate arguments
    validated_args, error = validate_function_args(arguments, AddressInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save address: {error}",
            success=False,
            data=arguments
        )
    
    # Check if validation returned None
    if validated_args is None:
        return FunctionResult(
            message="No valid fields provided to save",
            success=False,
            data=arguments
        )
    
    # If only CEP was provided, try to auto-complete with ViaCEP
    if "cep" in validated_args and validated_args["cep"]:
        cep = validated_args["cep"]
        
        # If only CEP was provided (without other fields), query ViaCEP
        if not any(k in validated_args for k in ["street", "city", "state"]):
            spinner = show_loading("Looking up ZIP code in database...")
            spinner.start()
            
            try:
                dados_cep = consultar_cep(cep)
                
                # Extract standardized data
                endereco_completo = extrair_dados_endereco(dados_cep)
                
                # Update validated_args with ViaCEP data
                validated_args.update(endereco_completo)
                
                spinner.stop()
                logger.info(f"CEP {cep} found: {endereco_completo.get('city')}/{endereco_completo.get('state')}")

            except Exception as e:
                spinner.stop()
                logger.error(f"Error looking up ZIP code: {str(e)}")
                return FunctionResult(
                    message=f"Could not look up ZIP code. Please provide the complete address.",
                    success=False,
                    data=arguments
                )
    
    # Update patient with whatever fields are provided (partial updates allowed)
    try:
        session.patient.update(**validated_args)
    except ValidationError as e:
        error_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
        return FunctionResult(
            message=f"Error saving address: {error_msg}",
            success=False,
            data=arguments
        )
    
    # Build confirmation message with collected fields
    collected_parts = []
    if "street" in validated_args and validated_args["street"]:
        collected_parts.append(f"Street: {validated_args['street']}")
    if "city" in validated_args and validated_args["city"]:
        collected_parts.append(f"City: {validated_args['city']}")
    if "state" in validated_args and validated_args["state"]:
        collected_parts.append(f"State: {validated_args['state']}")
    if "cep" in validated_args and validated_args["cep"]:
        collected_parts.append(f"ZIP/CEP: {validated_args['cep']}")
    
    # Check if all address fields are now complete
    all_fields_complete = all([
        session.patient.street,
        session.patient.city,
        session.patient.state,
        session.patient.cep
    ])
    
    message = ""
    trigger_action = None
    
    if collected_parts:
        message = f"Address information saved:\n" + "\n".join(collected_parts)
    else:
        message = "Address information saved."
    
    # If all fields are complete, proceed to doctors selection
    if all_fields_complete:
        message += "\n\n✓ Complete address registered!"
        
        # Signal to display doctors
        trigger_action = "display_doctors"
        logger.info("Address complete, triggering doctor display")
        
        # Advance stage to SCHEDULING
        if session.is_stage_complete():
            session.advance_stage(ConversationStage.SCHEDULING)
            logger.info("Address stage complete, advanced to SCHEDULING")
    
    return FunctionResult(
        message=message,
        trigger_action=trigger_action,
        success=True,
        data=validated_args
    )


# ============================================================
# APPOINTMENT SCHEDULING TOOL (Stage 5: Provider & Schedule)
# ============================================================

def get_available_doctors() -> list:
    """Get list of available doctors with their schedules.
    
    Returns:
        List of doctor dictionaries with availability
    """
    return MOCK_DOCTORS


def format_doctors_display() -> str:
    """Format doctors and their available slots for display.
    
    Returns:
        Formatted string with doctor information
    """
    output_lines = []
    output_lines.append("🏥 Available Doctors and Schedules:\n")
    
    for idx, doctor in enumerate(MOCK_DOCTORS, 1):
        output_lines.append(f"\n{idx}. {doctor['name']} - {doctor['specialty']}")
        output_lines.append(f"   Provider ID: {doctor['provider_id']}")
        output_lines.append("   Available slots:")
        
        for slot in doctor['available_slots']:
            output_lines.append(
                f"   • {slot['weekday']}, {slot['date']} at {slot['time']}"
            )
    
    return "\n".join(output_lines)


APPOINTMENT_INFO_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_appointment_info",
        "description": "Collect appointment scheduling information including provider ID, appointment date/time, and appointment type. Before calling this, you should display the available doctors and their schedules to the patient using the display_available_doctors function.",
        "parameters": {
            "type": "object",
            "properties": {
                "provider_id": {
                    "type": "string",
                    "description": "The provider ID of the selected doctor (e.g., 'DR001', 'DR002')"
                },
                "appointment_datetime": {
                    "type": "string",
                    "description": "The selected appointment date and time in ISO format YYYY-MM-DD HH:MM (e.g., '2025-12-12 09:00')"
                },
                "appointment_type": {
                    "type": "string",
                    "description": "Type of appointment (e.g., 'New Patient Visit', 'Follow-up', 'Consultation', 'Annual Physical')"
                }
            },
            "required": []
        }
    }
}


DISPLAY_DOCTORS_TOOL = {
    "type": "function",
    "function": {
        "name": "display_available_doctors",
        "description": "Display the list of available doctors with their specialties and available appointment slots. Call this function before collecting appointment information so the patient can see their options.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}


def handle_display_available_doctors(arguments: dict | None = None, session: SessionContext | None = None) -> FunctionResult:
    """Handle displaying available doctors to the patient.
    
    Args:
        arguments: Not used, but included for consistency
        session: SessionContext instance (not used but for consistency)
        
    Returns:
        FunctionResult with formatted doctor availability information
    """
    result = format_doctors_display()
    logger.info("Displaying available doctors")
    return FunctionResult(message=result, success=True)


def handle_collect_appointment_info(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_appointment_info function call and update patient.
    
    Args:
        arguments: Dictionary containing appointment information fields
        session: SessionContext instance containing patient data and appointment tracking
        
    Returns:
        FunctionResult with appointment confirmation
    """
    # Guard: Ensure we're at the SCHEDULING stage before accepting appointment info
    # This prevents skipping required prior steps (patient info, insurance, complaint, address)
    if session.stage != ConversationStage.SCHEDULING:
        logger.warning(
            f"Attempted to collect appointment info at stage {session.stage.value}, "
            f"expected SCHEDULING stage"
        )
        return FunctionResult(
            message="Cannot schedule appointment yet. Please complete all prior steps first "
                    "(patient information, insurance, chief complaint, and address).",
            success=False,
            data=arguments
        )
    
    # Validate arguments
    validated_args, error = validate_function_args(arguments, AppointmentInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save appointment information: {error}",
            success=False,
            data=arguments
        )
    
    # Check if any fields were provided
    if validated_args is None or not validated_args:
        return FunctionResult(
            message="No fields provided to save",
            success=False,
            data=arguments
        )
    
    # Update patient with new data
    try:
        session.patient.update(**validated_args)
    except ValidationError as e:
        error_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
        return FunctionResult(
            message=f"Could not save appointment information: {error_msg}",
            success=False,
            data=arguments
        )
    
    # Mark that appointment has been selected
    session.appointment_selected = True
    
    # Build confirmation message
    confirmation_parts = []
    
    if "provider_id" in validated_args and validated_args["provider_id"]:
        # Find doctor name
        doctor_name = next(
            (doc["name"] for doc in MOCK_DOCTORS if doc["provider_id"] == validated_args["provider_id"]),
            validated_args["provider_id"]
        )
        confirmation_parts.append(f"Provider: {doctor_name}")
    
    if "appointment_datetime" in validated_args and validated_args["appointment_datetime"]:
        confirmation_parts.append(f"Date & Time: {validated_args['appointment_datetime']}")
    
    if "appointment_type" in validated_args and validated_args["appointment_type"]:
        confirmation_parts.append(f"Type: {validated_args['appointment_type']}")
    
    if confirmation_parts:
        message = "✓ Appointment scheduled:\n" + "\n".join(confirmation_parts)
    else:
        message = "I've saved your appointment information."
    
    logger.info(f"Appointment scheduled for patient: {confirmation_parts}")
    
    # Advance stage if appointment info is complete
    if session.is_stage_complete():
        session.advance_stage(ConversationStage.CONFIRMATION)
        logger.info("Appointment stage complete, advanced to CONFIRMATION")
    
    return FunctionResult(message=message, success=True, data=validated_args)




