"""Patient information collection functions and handlers."""

import logging
from typing import Optional
from pydantic import BaseModel, Field, ValidationError, field_validator
import re
from mock_data import MOCK_DOCTORS
from google_maps_lib import validate_address, format_validation_message
from viacep_lib import consultar_cep, extrair_dados_endereco
from ui import show_loading
from session import SessionContext, FunctionResult

logger = logging.getLogger(__name__)


# ============================================================
# PYDANTIC MODELS FOR FUNCTION ARGUMENT VALIDATION
# ============================================================

class PatientInfoArgs(BaseModel):
    """Validation model for patient information arguments."""
    first_name: Optional[str] = Field(None, min_length=2)
    last_name: Optional[str] = Field(None, min_length=2)
    date_of_birth: Optional[str] = None
    
    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(class_, value: Optional[str]) -> Optional[str]:
        """Validate name fields - accepts Unicode characters for international names."""
        if value is None:
            return value
        # Permite letras (incluindo acentuadas), espaços, hífens e apóstrofos
        if not re.match(r"^[\w\s\-']+$", value, re.UNICODE):
            raise ValueError("Name can only contain letters, spaces, hyphens, and apostrophes")
        return value


class InsuranceInfoArgs(BaseModel):
    """Validation model for insurance information arguments."""
    payer_name: Optional[str] = Field(None, min_length=2)
    insurance_id: Optional[str] = None


class ChiefComplaintArgs(BaseModel):
    """Validation model for chief complaint arguments."""
    chief_complaint: Optional[str] = Field(None, min_length=3)


class AddressInfoArgs(BaseModel):
    """Validation model for address information arguments."""
    street: Optional[str] = Field(None, min_length=3)
    city: Optional[str] = Field(None, min_length=2)
    state: Optional[str] = None
    cep: Optional[str] = None
    
    @field_validator("cep")
    @classmethod
    def validate_cep(class_, value: Optional[str]) -> Optional[str]:
        """Valida formato de CEP brasileiro."""
        if value is None:
            return value
        # Remove caracteres não numéricos
        cep_limpo = re.sub(r'[^0-9]', '', value)
        
        # CEP brasileiro tem 8 dígitos
        if len(cep_limpo) != 8:
            raise ValueError("CEP deve ter 8 dígitos")
        
        # Retorna formatado
        return f"{cep_limpo[:5]}-{cep_limpo[5:]}"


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

def validate_function_args(args: dict, model_class: type[BaseModel]) -> tuple[dict, Optional[str]]:
    """Validate function arguments using a Pydantic model.
    
    Args:
        args: Dictionary of function arguments
        model_class: Pydantic model class for validation
        
    Returns:
        Tuple of (validated_args_dict, error_message)
        If validation succeeds, error_message is None
        If validation fails, error_message contains the error description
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
        return args, f"Validation error: {error_str}"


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
    # Validate arguments
    validated_args, error = validate_function_args(arguments, PatientInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save patient information: {error}",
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
    # Validate arguments
    validated_args, error = validate_function_args(arguments, InsuranceInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save insurance information: {error}",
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
    # Validate arguments
    validated_args, error = validate_function_args(arguments, ChiefComplaintArgs)
    if error:
        return FunctionResult(
            message=f"Could not save chief complaint: {error}",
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
    return FunctionResult(message=message, success=True, data=validated_args)


# ============================================================
# ADDRESS INFORMATION TOOL (Stage 4: Address Details)
# ============================================================

ADDRESS_INFO_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_address_info",
        "description": "Coleta informações de endereço do paciente incluindo rua, cidade, estado e CEP. Você DEVE coletar TODOS os quatro campos (rua, cidade, estado e CEP) do paciente. Para endereços brasileiros, o estado deve ser a sigla de 2 letras (ex: 'SP', 'RJ', 'MG'). O CEP deve ter 8 dígitos, podendo ser informado com ou sem hífen (ex: '01310-100' ou '01310100').",
        "parameters": {
            "type": "object",
            "properties": {
                "street": {
                    "type": "string",
                    "description": "Endereço da rua do paciente (ex: 'Rua das Flores, 123' ou 'Avenida Paulista, 1000 Apto 5B') - OBRIGATÓRIO"
                },
                "city": {
                    "type": "string",
                    "description": "Cidade do paciente (ex: 'São Paulo', 'Rio de Janeiro', 'Belo Horizonte') - OBRIGATÓRIO"
                },
                "state": {
                    "type": "string",
                    "description": "Estado do paciente (sigla UF com 2 letras, ex: 'SP', 'RJ', 'MG') - OBRIGATÓRIO"
                },
                "cep": {
                    "type": "string",
                    "description": "CEP brasileiro do paciente (8 dígitos, ex: '01310-100' ou '01310100') - OBRIGATÓRIO. Se fornecido apenas o CEP, os outros campos podem ser autocompletados."
                }
            },
            "required": []
        }
    }
}


def handle_collect_address_info(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_address_info function call and update patient.
    
    Integrado com ViaCEP para autocompletar endereço brasileiro quando CEP é fornecido.
    
    Args:
        arguments: Dictionary containing address information fields (any can be partial)
        session: SessionContext instance containing patient data
        
    Returns:
        FunctionResult with address confirmation and optional trigger to display doctors
    """
    # Validate arguments
    validated_args, error = validate_function_args(arguments, AddressInfoArgs)
    if error:
        return FunctionResult(
            message=f"Não foi possível salvar o endereço: {error}",
            success=False,
            data=arguments
        )
    
    # Se apenas CEP foi fornecido, tenta autocompletar com ViaCEP
    if "cep" in validated_args and validated_args["cep"]:
        cep = validated_args["cep"]
        
        # Se apenas CEP foi fornecido (sem outros campos), consulta ViaCEP
        if not any(k in validated_args for k in ["street", "city", "state"]):
            spinner = show_loading("Consultando CEP na base de dados...")
            spinner.start()
            
            try:
                dados_cep = consultar_cep(cep)
                
                if not dados_cep.get("erro"):
                    # Extrai dados padronizados
                    endereco_completo = extrair_dados_endereco(dados_cep)
                    
                    # Atualiza validated_args com dados da ViaCEP
                    validated_args.update(endereco_completo)
                    
                    spinner.stop()
                    logger.info(f"CEP {cep} encontrado: {endereco_completo.get('city')}/{endereco_completo.get('state')}")
                else:
                    spinner.stop()
                    return FunctionResult(
                        message=f"CEP {cep} não encontrado. Por favor, verifique o CEP ou forneça o endereço completo.",
                        success=False,
                        data=arguments
                    )
            except Exception as e:
                spinner.stop()
                logger.error(f"Erro ao consultar CEP: {str(e)}")
                return FunctionResult(
                    message=f"Não foi possível consultar o CEP. Por favor, forneça o endereço completo.",
                    success=False,
                    data=arguments
                )
    
    # Update patient with whatever fields are provided (partial updates allowed)
    try:
        session.patient.update(**validated_args)
    except ValidationError as e:
        error_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
        return FunctionResult(
            message=f"Erro ao salvar endereço: {error_msg}",
            success=False,
            data=arguments
        )
    
    # Build confirmation message with collected fields
    collected_parts = []
    if "street" in validated_args and validated_args["street"]:
        collected_parts.append(f"Rua: {validated_args['street']}")
    if "city" in validated_args and validated_args["city"]:
        collected_parts.append(f"Cidade: {validated_args['city']}")
    if "state" in validated_args and validated_args["state"]:
        collected_parts.append(f"Estado: {validated_args['state']}")
    if "cep" in validated_args and validated_args["cep"]:
        collected_parts.append(f"CEP: {validated_args['cep']}")
    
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
        message = f"Informações de endereço salvas:\n" + "\n".join(collected_parts)
    else:
        message = "Informações de endereço salvas."
    
    # If all fields are complete, proceed to doctors selection
    if all_fields_complete:
        message += "\n\n✓ Endereço completo registrado!"
        
        # Signal to display doctors
        trigger_action = "display_doctors"
        logger.info("Address complete, triggering doctor display")
    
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
    # Validate arguments
    validated_args, error = validate_function_args(arguments, AppointmentInfoArgs)
    if error:
        return FunctionResult(
            message=f"Could not save appointment information: {error}",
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
    return FunctionResult(message=message, success=True, data=validated_args)




