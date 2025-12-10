"""Google Maps API integration for address validation."""

import googlemaps
import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional, Dict, Any

# Load environment variables from .env file in the project root
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

_client: Optional[googlemaps.Client] = None


def get_client() -> googlemaps.Client:
    """Get or create Google Maps client instance (singleton pattern)."""
    global _client
    if _client is None:
        api_key = os.getenv("GOOGLE_MAPS_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY not found in environment variables")
        _client = googlemaps.Client(key=api_key)
    return _client


def validate_address(
    street: str,
    city: str,
    state: str,
    zip_code: str
) -> Dict[str, Any]:
    """Validate address using Google Maps Geocoding API.
    
    Args:
        street: Street address
        city: City name
        state: State (2-letter code for US)
        zip_code: Zip/postal code
        
    Returns:
        Dictionary with validation results:
        {
            "valid": bool,              # True if address found
            "formatted_address": str,   # Google's formatted address
            "error": str,               # Error message if validation failed
            "components": dict          # Address components from Google
        }
    """
    # Build full address string
    full_address = f"{street}, {city}, {state} {zip_code}"
    
    try:
        client = get_client()
        
        # Call Geocoding API
        geocode_result = client.geocode(full_address)
        
        # Check if we got results
        if not geocode_result or len(geocode_result) == 0:
            return {
                "valid": False,
                "formatted_address": None,
                "error": "Address not found. Please verify the address details.",
                "components": None
            }
        
        # Get the first (best) result
        result = geocode_result[0]
        
        # Extract formatted address
        formatted_address = result.get("formatted_address", "")
        
        # Extract address components for detailed validation
        components = {}
        for component in result.get("address_components", []):
            types = component.get("types", [])
            long_name = component.get("long_name")
            short_name = component.get("short_name")
            
            if "street_number" in types:
                components["street_number"] = long_name
            elif "route" in types:
                components["route"] = long_name
            elif "locality" in types:
                components["city"] = long_name
            elif "administrative_area_level_1" in types:
                # For most countries (USA, etc.)
                components["state"] = short_name or long_name
            elif "administrative_area_level_2" in types:
                # For some countries like Brazil - use as city if locality not found
                if "city" not in components:
                    components["city"] = long_name
            elif "postal_code" in types:
                components["zip_code"] = long_name
            elif "country" in types:
                components["country"] = short_name
        
        # Validation successful
        return {
            "valid": True,
            "formatted_address": formatted_address,
            "error": None,
            "components": components
        }
        
    except googlemaps.exceptions.ApiError as e:
        # API error (invalid key, quota exceeded, etc.)
        return {
            "valid": True,  # Fallback: accept address on API failure
            "formatted_address": full_address,
            "error": f"Unable to validate address at this time. Proceeding with entered address.",
            "components": None
        }
    except googlemaps.exceptions.Timeout:
        # Request timeout
        return {
            "valid": True,  # Fallback: accept address on timeout
            "formatted_address": full_address,
            "error": "Address validation timed out. Proceeding with entered address.",
            "components": None
        }
    except Exception as e:
        # Any other error
        return {
            "valid": True,  # Fallback: accept address on unexpected error
            "formatted_address": full_address,
            "error": f"Address validation unavailable. Proceeding with entered address.",
            "components": None
        }


def format_validation_message(validation_result: Dict[str, Any]) -> str:
    """Format validation result into a human-readable message.
    
    Args:
        validation_result: Result from validate_address()
        
    Returns:
        Formatted message string
    """
    if not validation_result["valid"]:
        # Address not found
        return f"⚠️ {validation_result['error']}"
    
    if validation_result["error"]:
        # API error/fallback - show warning but proceed
        return f"ℹ️ {validation_result['error']}"
    
    # Valid address - show formatted version
    formatted = validation_result["formatted_address"]
    return f"✓ Address validated: {formatted}"
