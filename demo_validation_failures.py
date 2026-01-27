#!/usr/bin/env python3
"""
Demonstration script showing validation failure examples and their impact.
This script illustrates the inconsistency issue in validate_function_args.
"""

import sys
from typing import Tuple, Optional
from pydantic import ValidationError

# Add current directory to path
sys.path.insert(0, '/home/runner/work/health-ai-assistant/health-ai-assistant')

from models import Patient


def validate_function_args(args: dict, model_class) -> Tuple[dict, Optional[str]]:
    """Current implementation from patient_handlers.py"""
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
        return args, f"Validation error: {error_str}"


def print_result(title: str, args: dict, validated_args: dict, error: Optional[str]):
    """Helper to print validation results"""
    print(f"\n{'='*70}")
    print(f"{title}")
    print(f"{'='*70}")
    print(f"Input args:      {args}")
    print(f"Validated args:  {validated_args}")
    print(f"Error:           {error}")
    print(f"None included?:  {any(v is None for v in validated_args.values())}")


def main():
    print("\n🔍 VALIDATION FAILURE EXAMPLES - Demonstrating the Inconsistency Issue")
    print("=" * 70)
    
    # Example 1: Name too short (FAILURE)
    print("\n\n📌 EXAMPLE 1: Name Too Short (VALIDATION FAILS)")
    args1_fail = {
        "first_name": "J",  # Invalid: too short
        "last_name": "Doe",
        "date_of_birth": None
    }
    validated1_fail, error1_fail = validate_function_args(args1_fail, Patient)
    print_result("❌ Validation FAILED", args1_fail, validated1_fail, error1_fail)
    
    # Example 1: Same data but valid (SUCCESS for comparison)
    print("\n\n📌 EXAMPLE 1b: Valid Name (VALIDATION SUCCEEDS)")
    args1_success = {
        "first_name": "John",  # Valid
        "last_name": "Doe",
        "date_of_birth": None
    }
    validated1_success, error1_success = validate_function_args(args1_success, Patient)
    print_result("✅ Validation SUCCEEDED", args1_success, validated1_success, error1_success)
    
    print("\n⚠️  INCONSISTENCY: Failed validation includes None, succeeded validation excludes it!")
    
    # Example 2: Invalid date format (FAILURE)
    print("\n\n📌 EXAMPLE 2: Invalid Date Format (VALIDATION FAILS)")
    args2_fail = {
        "first_name": "Maria",
        "last_name": None,
        "date_of_birth": "15/05/1990"  # Wrong format
    }
    validated2_fail, error2_fail = validate_function_args(args2_fail, Patient)
    print_result("❌ Validation FAILED", args2_fail, validated2_fail, error2_fail)
    
    # Example 2: Valid date format (SUCCESS)
    print("\n\n📌 EXAMPLE 2b: Valid Date Format (VALIDATION SUCCEEDS)")
    args2_success = {
        "first_name": "Maria",
        "last_name": None,
        "date_of_birth": "1990-05-15"  # Correct format
    }
    validated2_success, error2_success = validate_function_args(args2_success, Patient)
    print_result("✅ Validation SUCCEEDED", args2_success, validated2_success, error2_success)
    
    print("\n⚠️  INCONSISTENCY: last_name=None is present in failure, absent in success!")
    
    # Example 3: Invalid CEP (FAILURE)
    print("\n\n📌 EXAMPLE 3: Invalid Brazilian CEP (VALIDATION FAILS)")
    args3_fail = {
        "street": "Rua das Flores, 123",
        "city": "São Paulo",
        "state": "SP",
        "cep": "ABC"  # Invalid
    }
    validated3_fail, error3_fail = validate_function_args(args3_fail, Patient)
    print_result("❌ Validation FAILED", args3_fail, validated3_fail, error3_fail)
    
    # Example 3: Valid CEP (SUCCESS)
    print("\n\n📌 EXAMPLE 3b: Valid Brazilian CEP (VALIDATION SUCCEEDS)")
    args3_success = {
        "street": "Rua das Flores, 123",
        "city": "São Paulo",
        "state": "SP",
        "cep": "01310100"  # Valid (will be formatted)
    }
    validated3_success, error3_success = validate_function_args(args3_success, Patient)
    print_result("✅ Validation SUCCEEDED", args3_success, validated3_success, error3_success)
    
    # Example 4: Invalid state with None field (FAILURE)
    print("\n\n📌 EXAMPLE 4: Invalid State Code (VALIDATION FAILS)")
    args4_fail = {
        "street": "Av. Paulista, 1000",
        "city": "São Paulo",
        "state": "XX",  # Invalid state
        "cep": "01310-100",
        "insurance_id": None
    }
    validated4_fail, error4_fail = validate_function_args(args4_fail, Patient)
    print_result("❌ Validation FAILED", args4_fail, validated4_fail, error4_fail)
    
    # Example 4: Valid state (SUCCESS)
    print("\n\n📌 EXAMPLE 4b: Valid State Code (VALIDATION SUCCEEDS)")
    args4_success = {
        "street": "Av. Paulista, 1000",
        "city": "São Paulo",
        "state": "SP",  # Valid state
        "cep": "01310-100",
        "insurance_id": None
    }
    validated4_success, error4_success = validate_function_args(args4_success, Patient)
    print_result("✅ Validation SUCCEEDED", args4_success, validated4_success, error4_success)
    
    print("\n⚠️  INCONSISTENCY: insurance_id=None is present in failure, absent in success!")
    
    # Example 5: Future date (FAILURE)
    print("\n\n📌 EXAMPLE 5: Future Date of Birth (VALIDATION FAILS)")
    args5_fail = {
        "first_name": "Bob",
        "last_name": "Smith",
        "date_of_birth": "2027-01-01",  # Future date
        "chief_complaint": None
    }
    validated5_fail, error5_fail = validate_function_args(args5_fail, Patient)
    print_result("❌ Validation FAILED", args5_fail, validated5_fail, error5_fail)
    
    # Example 5: Valid past date (SUCCESS)
    print("\n\n📌 EXAMPLE 5b: Valid Date of Birth (VALIDATION SUCCEEDS)")
    args5_success = {
        "first_name": "Bob",
        "last_name": "Smith",
        "date_of_birth": "1985-01-01",  # Valid past date
        "chief_complaint": None
    }
    validated5_success, error5_success = validate_function_args(args5_success, Patient)
    print_result("✅ Validation SUCCEEDED", args5_success, validated5_success, error5_success)
    
    print("\n⚠️  INCONSISTENCY: chief_complaint=None is present in failure, absent in success!")
    
    # Summary
    print("\n\n" + "="*70)
    print("📊 SUMMARY OF THE ISSUE")
    print("="*70)
    print("""
When validation FAILS:
  → Returns original args dict WITH None values
  → Example: {"first_name": "J", "last_name": "Doe", "date_of_birth": None}

When validation SUCCEEDS:
  → Returns model_dump(exclude_none=True) WITHOUT None values  
  → Example: {"first_name": "John", "last_name": "Doe"}

This inconsistency can cause:
  1. None values to accidentally overwrite existing patient data
  2. Different data structures in success vs. failure paths
  3. Unpredictable behavior in error handling code
  4. Confusion for the LLM about what data was actually collected

RECOMMENDED FIX:
  Apply exclude_none logic to BOTH success and failure cases for consistency.
""")
    
    print("\n✅ Demo complete! See VALIDATION_EXAMPLES.md for detailed documentation.\n")


if __name__ == "__main__":
    main()
