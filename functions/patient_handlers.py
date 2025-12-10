"""Patient information collection functions and handlers."""

import logging
from mock_data import MOCK_DOCTORS
from google_maps_lib import validate_address, format_validation_message
from ui import show_loading
from session import SessionContext, FunctionResult

logger = logging.getLogger(__name__)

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
    # Normalize first and last names
    if "first_name" in arguments and arguments["first_name"]:
        arguments["first_name"] = normalize_name(arguments["first_name"])
    if "last_name" in arguments and arguments["last_name"]:
        arguments["last_name"] = normalize_name(arguments["last_name"])
    
    # Update patient with new data
    session.patient.update(**arguments)
    
    # Return confirmation with what was collected
    collected_fields = list(arguments.keys())
    message = f"Successfully saved: {', '.join(collected_fields)}"
    logger.info(f"Patient info updated: {collected_fields}")
    
    return FunctionResult(message=message, success=True, data=arguments)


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
    # Update patient with new data
    session.patient.update(**arguments)
    
    # Return confirmation with what was collected
    collected_fields = list(arguments.keys())
    message = f"Successfully saved: {', '.join(collected_fields)}"
    logger.info(f"Insurance info updated: {collected_fields}")
    
    return FunctionResult(message=message, success=True, data=arguments)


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
    # Update patient with new data
    session.patient.update(**arguments)
    
    # Return confirmation with empathetic response
    if "chief_complaint" in arguments and arguments["chief_complaint"]:
        message = f"Thank you for sharing. I've noted your concern: {arguments['chief_complaint']}. Let me gather some more information to help you better."
    else:
        message = "I've saved your information."
    
    logger.info(f"Chief complaint updated: {arguments.get('chief_complaint', 'N/A')}")
    return FunctionResult(message=message, success=True, data=arguments)


# ============================================================
# ADDRESS INFORMATION TOOL (Stage 4: Address Details)
# ============================================================

ADDRESS_INFO_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_address_info",
        "description": "Collect patient's address information including street, city, state, and zip code. You MUST collect ALL FOUR fields (street, city, state, and zip code) from the patient. Do not proceed until you have all four components. For US addresses, state should be the 2-letter abbreviation (e.g., 'CA', 'NY', 'TX').",
        "parameters": {
            "type": "object",
            "properties": {
                "street": {
                    "type": "string",
                    "description": "Patient's street address (e.g., '123 Main Street' or '456 Oak Avenue, Apt 5B') - REQUIRED"
                },
                "city": {
                    "type": "string",
                    "description": "Patient's city (e.g., 'San Francisco', 'New York', 'Austin') - REQUIRED"
                },
                "state": {
                    "type": "string",
                    "description": "Patient's state (2-letter abbreviation for US addresses, e.g., 'CA', 'NY', 'TX') - REQUIRED"
                },
                "zip_code": {
                    "type": "string",
                    "description": "Patient's zip code or postal code (e.g., '94102', '10001') - REQUIRED"
                }
            },
            "required": []
        }
    }
}


def handle_collect_address_info(arguments: dict, session: SessionContext) -> FunctionResult:
    """Handle the collect_address_info function call and update patient.
    
    Args:
        arguments: Dictionary containing address information fields (any can be partial)
        session: SessionContext instance containing patient data
        
    Returns:
        FunctionResult with address confirmation and optional trigger to display doctors
    """
    # Update patient with whatever fields are provided (partial updates allowed)
    session.patient.update(**arguments)
    
    # Build confirmation message with collected fields
    collected_parts = []
    if "street" in arguments and arguments["street"]:
        collected_parts.append(f"Street: {arguments['street']}")
    if "city" in arguments and arguments["city"]:
        collected_parts.append(f"City: {arguments['city']}")
    if "state" in arguments and arguments["state"]:
        collected_parts.append(f"State: {arguments['state']}")
    if "zip_code" in arguments and arguments["zip_code"]:
        collected_parts.append(f"Zip Code: {arguments['zip_code']}")
    
    # Check if all address fields are now complete
    all_fields_complete = all([
        session.patient.street,
        session.patient.city,
        session.patient.state,
        session.patient.zip_code
    ])
    
    message = ""
    trigger_action = None
    
    if collected_parts:
        message = f"Address information saved:\n" + "\n".join(collected_parts)
    else:
        message = "I've saved your address information."
    
    # Validate address if all fields are complete
    if all_fields_complete:
        message += "\n\n⏳ Validating address..."
        logger.info(f"Validating address: {session.patient.street}, {session.patient.city}, {session.patient.state} {session.patient.zip_code}")
        
        # Show loading message in UI
        spinner = show_loading("Validating address with Google Maps...")
        spinner.start()
        
        try:
            validation_result = validate_address(
                street=session.patient.street or "",
                city=session.patient.city or "",
                state=session.patient.state or "",
                zip_code=session.patient.zip_code or ""
            )
        except Exception as e:
            logger.error(f"Address validation error: {str(e)}")
            spinner.stop()
            return FunctionResult(message="Address validation failed. Please try again.", success=False)
        finally:
            spinner.stop()
        
        # Format validation message
        validation_msg = format_validation_message(validation_result)
        message += "\n\n" + validation_msg
        
        # If address is invalid, ask user to correct it
        if not validation_result["valid"]:
            message += "\n\nPlease verify and provide the correct address details. I'll need the street, city, state, and zip code."
            return FunctionResult(message=message, success=False)
        
        # If address is valid or fallback accepted, update with formatted address if available
        if validation_result["formatted_address"] and validation_result["components"]:
            # Update patient with validated components (accepting minor variations)
            components = validation_result["components"]
            
            # Build validated street address from Google's components
            validated_street = session.patient.street  # Keep original by default
            if "street_number" in components and "route" in components:
                validated_street = f"{components['street_number']} {components['route']}"
            elif "route" in components:
                # If only route is available, use it
                validated_street = components['route']
            
            # Check if the street name from Google is significantly different from input
            # This helps catch fake/non-existent addresses where Google finds something else
            input_street_lower = (session.patient.street or "").lower().strip()
            validated_street_lower = (validated_street or "").lower().strip()
            
            # If the streets are completely different, update to use Google's version
            # and add a notification about the change
            if validated_street_lower != input_street_lower:
                message += f"\n\n⚠️ Note: The street name was updated from '{session.patient.street}' to '{validated_street}' based on the validated address."
            
            # Update patient with all validated data from Google's response
            # Use Google's data as source of truth for all fields
            session.patient.update(
                street=validated_street,
                city=components.get("city") or session.patient.city,
                state=components.get("state") or session.patient.state,
                zip_code=components.get("zip_code") or session.patient.zip_code
            )
        
        # Add success message
        if validation_result["valid"] and not validation_result["error"]:
            message += "\n\n✓ Address successfully validated!"
        
        # Signal to display doctors
        trigger_action = "display_doctors"
        logger.info("Address validation complete, triggering doctor display")
    
    return FunctionResult(
        message=message,
        trigger_action=trigger_action,
        success=True,
        data=arguments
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
    # Update patient with new data
    session.patient.update(**arguments)
    
    # Mark that appointment has been selected
    session.appointment_selected = True
    
    # Build confirmation message
    confirmation_parts = []
    
    if "provider_id" in arguments and arguments["provider_id"]:
        # Find doctor name
        doctor_name = next(
            (doc["name"] for doc in MOCK_DOCTORS if doc["provider_id"] == arguments["provider_id"]),
            arguments["provider_id"]
        )
        confirmation_parts.append(f"Provider: {doctor_name}")
    
    if "appointment_datetime" in arguments and arguments["appointment_datetime"]:
        confirmation_parts.append(f"Date & Time: {arguments['appointment_datetime']}")
    
    if "appointment_type" in arguments and arguments["appointment_type"]:
        confirmation_parts.append(f"Type: {arguments['appointment_type']}")
    
    if confirmation_parts:
        message = "✓ Appointment scheduled:\n" + "\n".join(confirmation_parts)
    else:
        message = "I've saved your appointment information."
    
    logger.info(f"Appointment scheduled for patient: {confirmation_parts}")
    return FunctionResult(message=message, success=True, data=arguments)




