#!/usr/bin/env python3
"""Test script for Phase 1 implementation."""

import sys
from pydantic import ValidationError

def test_pydantic_patient_model():
    """Test that Patient model uses Pydantic validation."""
    print("\n🧪 Testing Pydantic Patient Model...")
    
    from models import Patient
    
    # Test 1: Create empty patient
    try:
        patient = Patient()
        print("✅ Patient model instantiation successful")
    except Exception as e:
        print(f"❌ Failed to create Patient: {e}")
        return False
    
    # Test 2: Valid data update
    try:
        patient.update(
            first_name="John",
            last_name="Doe",
            date_of_birth="1990-05-15"
        )
        assert patient.first_name == "John"
        assert patient.last_name == "Doe"
        print("✅ Valid data update works correctly")
    except Exception as e:
        print(f"❌ Valid data update failed: {e}")
        return False
    
    # Test 3: Invalid date of birth
    try:
        patient2 = Patient()
        patient2.update(date_of_birth="2027-01-01")  # Future date
        print("❌ Should have rejected future date")
        return False
    except ValidationError:
        print("✅ Future date validation works")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    # Test 4: Invalid CEP
    try:
        patient3 = Patient()
        patient3.update(cep="ABCDE")  # Invalid format
        print("❌ Should have rejected invalid CEP")
        return False
    except ValidationError:
        print("✅ CEP validation works")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    # Test 5: Valid CEPs (Brazilian format)
    try:
        patient4 = Patient()
        patient4.update(cep="01310-100")  # Already formatted
        patient5 = Patient()
        patient5.update(cep="01310100")  # Will be formatted automatically
        assert patient4.cep == "01310-100"
        assert patient5.cep == "01310-100"
        print("✅ Valid CEP formats accepted and normalized")
    except Exception as e:
        print(f"❌ Valid CEPs rejected: {e}")
        return False
    
    # Test 6: Portuguese names with accents
    try:
        patient6 = Patient()
        patient6.update(first_name="João", last_name="da Silva")
        patient7 = Patient()
        patient7.update(first_name="María", last_name="Gonçalves")
        patient8 = Patient()
        patient8.update(first_name="José", last_name="Luís")
        assert patient6.get_full_name() == "João da Silva"
        assert patient7.get_full_name() == "María Gonçalves"
        print("✅ Portuguese names with accents accepted")
    except Exception as e:
        print(f"❌ Portuguese names rejected: {e}")
        return False
    
    # Test 7: Brazilian state (UF) validation
    try:
        patient9 = Patient()
        patient9.update(state="SP")
        patient10 = Patient()
        patient10.update(state="sp")  # Should be normalized to uppercase
        assert patient9.state == "SP"
        assert patient10.state == "SP"
        print("✅ Valid Brazilian state (UF) accepted")
    except Exception as e:
        print(f"❌ Valid state rejected: {e}")
        return False
    
    # Test 8: Invalid Brazilian state
    try:
        patient11 = Patient()
        patient11.update(state="XX")  # Invalid UF
        print("❌ Should have rejected invalid UF")
        return False
    except ValidationError:
        print("✅ Invalid UF validation works")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    return True


def test_function_validation_models():
    """Test that function handlers use Pydantic validation."""
    print("\n🧪 Testing Function Validation Models...")
    
    from functions.patient_handlers import (
        PatientInfoArgs,
        InsuranceInfoArgs,
        ChiefComplaintArgs,
        AddressInfoArgs,
        AppointmentInfoArgs,
        validate_function_args
    )
    
    # Test 1: Valid patient info
    try:
        args = {"first_name": "Jane", "last_name": "Smith", "date_of_birth": "1995-03-20"}
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert error is None
        print("✅ PatientInfoArgs validation works")
    except Exception as e:
        print(f"❌ PatientInfoArgs validation failed: {e}")
        return False
    
    # Test 2: Invalid patient info (short name)
    try:
        args = {"first_name": "J", "last_name": "S"}  # Too short
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert error is not None  # Should have validation error
        print("✅ PatientInfoArgs rejects invalid names")
    except Exception as e:
        print(f"❌ PatientInfoArgs validation unexpected error: {e}")
        return False
    
    # Test 3: Valid insurance info
    try:
        args = {"payer_name": "Blue Cross", "insurance_id": "BC123456"}
        validated, error = validate_function_args(args, InsuranceInfoArgs)
        assert error is None
        print("✅ InsuranceInfoArgs validation works")
    except Exception as e:
        print(f"❌ InsuranceInfoArgs validation failed: {e}")
        return False
    
    # Test 4: Valid address with CEP (Brazilian format)
    try:
        args = {"street": "Avenida Paulista, 1578", "city": "São Paulo", "state": "SP", "cep": "01310-100"}
        validated, error = validate_function_args(args, AddressInfoArgs)
        assert error is None
        assert validated["cep"] == "01310-100"
        print("✅ AddressInfoArgs validation works with CEP")
    except Exception as e:
        print(f"❌ AddressInfoArgs validation failed: {e}")
        return False
    
    # Test 5: CEP auto-formatting
    try:
        args = {"cep": "01310100"}  # Without dash
        validated, error = validate_function_args(args, AddressInfoArgs)
        assert error is None
        assert validated["cep"] == "01310-100"  # Should be formatted
        print("✅ CEP auto-formatting works")
    except Exception as e:
        print(f"❌ CEP auto-formatting failed: {e}")
        return False
    
    # Test 6: Portuguese names with accents
    try:
        args = {"first_name": "José", "last_name": "Gonçalves", "date_of_birth": "1990-05-15"}
        validated, error = validate_function_args(args, PatientInfoArgs)
        assert error is None
        assert validated["first_name"] == "José"
        print("✅ PatientInfoArgs accepts Portuguese names with accents")
    except Exception as e:
        print(f"❌ PatientInfoArgs rejected Portuguese names: {e}")
        return False
    
    return True


def test_litellm_integration():
    """Test that LiteLLM is properly integrated."""
    print("\n🧪 Testing LiteLLM Integration...")
    
    try:
        from llm_client import send_message, stream_message, get_model, get_fallback_models
        print("✅ LiteLLM imports successful")
    except Exception as e:
        print(f"❌ LiteLLM imports failed: {e}")
        return False
    
    # Test that functions have retry decorators
    try:
        assert hasattr(send_message, '__wrapped__')  # Has retry decorator
        print("✅ send_message has retry decorator")
    except (AssertionError, AttributeError):
        print("⚠️  send_message may not have retry decorator (not critical)")
    
    # Test model configuration
    try:
        model = get_model()
        assert model is not None
        print(f"✅ Model configuration works (model: {model})")
    except Exception as e:
        print(f"❌ Model configuration failed: {e}")
        return False
    
    return True


def test_tenacity_retry():
    """Test that Tenacity retry is properly configured."""
    print("\n🧪 Testing Tenacity Retry Configuration...")
    
    try:
        from llm_client import RETRY_EXCEPTIONS
        from litellm.exceptions import RateLimitError, Timeout
        
        # Check that expected exceptions are in RETRY_EXCEPTIONS
        assert RateLimitError in RETRY_EXCEPTIONS
        assert Timeout in RETRY_EXCEPTIONS
        print("✅ Retry exceptions properly configured")
        
    except Exception as e:
        print(f"❌ Retry configuration check failed: {e}")
        return False
    
    return True


def test_config_updates():
    """Test that config has new LLM settings."""
    print("\n🧪 Testing Config Updates...")
    
    try:
        from config import Config
        
        # Check for new configuration attributes
        assert hasattr(Config, 'LLM_MODEL')
        assert hasattr(Config, 'LLM_FALLBACK_MODELS')
        print("✅ Config has new LLM settings")
        
    except Exception as e:
        print(f"❌ Config update check failed: {e}")
        return False
    
    return True


def test_backward_compatibility():
    """Test that existing functionality still works."""
    print("\n🧪 Testing Backward Compatibility...")
    
    try:
        from session import SessionContext
        from system_prompt import system_prompt
        
        # Create a session (this was the old way)
        session = SessionContext(system_prompt=system_prompt)
        
        # Check that patient is still created correctly
        assert session.patient is not None
        assert hasattr(session.patient, 'first_name')
        assert hasattr(session.patient, 'update')
        
        # Test updating patient (should work like before)
        session.patient.update(first_name="Test", last_name="User")
        assert session.patient.first_name == "Test"
        
        print("✅ Backward compatibility maintained")
        
    except Exception as e:
        print(f"❌ Backward compatibility check failed: {e}")
        return False
    
    return True


def main():
    """Run all Phase 1 tests."""
    print("=" * 60)
    print("🚀 Phase 1 Implementation Tests")
    print("=" * 60)
    
    tests = [
        ("Pydantic Patient Model", test_pydantic_patient_model),
        ("Function Validation Models", test_function_validation_models),
        ("LiteLLM Integration", test_litellm_integration),
        ("Tenacity Retry", test_tenacity_retry),
        ("Config Updates", test_config_updates),
        ("Backward Compatibility", test_backward_compatibility),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("=" * 60)
    print(f"Total: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 All Phase 1 tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
