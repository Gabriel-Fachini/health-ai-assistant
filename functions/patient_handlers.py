"""Patient information collection functions and handlers."""

from models import Patient

# Storage for collected patient data
patient = Patient()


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


def handle_collect_patient_info(arguments: dict) -> str:
    """Handle the collect_patient_info function call and update patient.
    
    Args:
        arguments: Dictionary containing patient information fields
        
    Returns:
        Confirmation message with collected fields
    """
    # Normalize first and last names
    if "first_name" in arguments and arguments["first_name"]:
        arguments["first_name"] = normalize_name(arguments["first_name"])
    if "last_name" in arguments and arguments["last_name"]:
        arguments["last_name"] = normalize_name(arguments["last_name"])
    
    # Update patient with new data
    patient.update(**arguments)
    
    # Return confirmation with what was collected
    collected_fields = list(arguments.keys())
    return f"Successfully saved: {', '.join(collected_fields)}"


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


def handle_collect_insurance_info(arguments: dict) -> str:
    """Handle the collect_insurance_info function call and update patient.
    
    Args:
        arguments: Dictionary containing insurance information fields
        
    Returns:
        Confirmation message with collected fields
    """
    # Update patient with new data
    patient.update(**arguments)
    
    # Return confirmation with what was collected
    collected_fields = list(arguments.keys())
    return f"Successfully saved: {', '.join(collected_fields)}"

