"""Integration test for Phase 2: State Machine and Structured Outputs"""

import logging
from session import SessionContext, ConversationStage, FunctionResult
from functions.patient_handlers import (
    handle_collect_patient_info,
    handle_collect_insurance_info,
    handle_collect_chief_complaint,
    handle_collect_address_info,
    handle_collect_appointment_info,
)
from system_prompt import system_prompt

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_conversation_flow_with_state_machine():
    """Test that handlers properly advance stages in a realistic conversation flow."""
    
    print("\n" + "=" * 70)
    print("Phase 2 Integration Test: State Machine + Structured Outputs")
    print("=" * 70)
    
    # Initialize session
    session = SessionContext(system_prompt=system_prompt)
    
    print(f"\n✓ Session initialized at stage: {session.stage.value}")
    
    # Advance from GREETING to PATIENT_INFO (simulating main.py)
    session.advance_stage(ConversationStage.PATIENT_INFO)
    print(f"✓ Advanced to {session.stage.value}")
    
    # Step 1: Collect patient info (partial)
    print("\n" + "-" * 70)
    print("Step 1: Collect partial patient info (first name only)")
    print("-" * 70)
    
    result = handle_collect_patient_info({"first_name": "Maria"}, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should still be patient_info)")
    assert session.stage == ConversationStage.PATIENT_INFO
    assert not session.is_stage_complete()
    print("✓ Stage did NOT advance (incomplete data)")
    
    # Step 2: Complete patient info
    print("\n" + "-" * 70)
    print("Step 2: Complete patient info (last name and DOB)")
    print("-" * 70)
    
    result = handle_collect_patient_info({
        "last_name": "Silva",
        "date_of_birth": "1985-05-15"
    }, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should be insurance)")
    assert session.stage == ConversationStage.INSURANCE
    assert session.patient.first_name == "Maria"
    assert session.patient.last_name == "Silva"
    print("✓ Stage advanced to INSURANCE (all patient info complete)")
    
    # Step 3: Collect insurance info
    print("\n" + "-" * 70)
    print("Step 3: Collect insurance info")
    print("-" * 70)
    
    result = handle_collect_insurance_info({
        "payer_name": "Unimed",
        "insurance_id": "12345-67890"
    }, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should be complaint)")
    assert session.stage == ConversationStage.COMPLAINT
    print("✓ Stage advanced to COMPLAINT")
    
    # Step 4: Collect chief complaint
    print("\n" + "-" * 70)
    print("Step 4: Collect chief complaint")
    print("-" * 70)
    
    result = handle_collect_chief_complaint({
        "chief_complaint": "Routine checkup and blood pressure monitoring"
    }, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should be address)")
    assert session.stage == ConversationStage.ADDRESS
    print("✓ Stage advanced to ADDRESS")
    
    # Step 5: Collect address (with CEP lookup)
    print("\n" + "-" * 70)
    print("Step 5: Collect address (testing progressive collection)")
    print("-" * 70)
    
    # First, collect street and city
    result = handle_collect_address_info({
        "street": "Avenida Paulista, 1578",
        "city": "São Paulo"
    }, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should still be address)")
    assert session.stage == ConversationStage.ADDRESS
    assert not session.is_stage_complete()
    print("✓ Stage did NOT advance (missing state and CEP)")
    
    # Now complete with state and CEP
    result = handle_collect_address_info({
        "state": "SP",
        "cep": "01310-200"
    }, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should be scheduling)")
    assert session.stage == ConversationStage.SCHEDULING
    assert result.trigger_action == "display_doctors"
    print("✓ Stage advanced to SCHEDULING (all address fields complete)")
    print("✓ Trigger action set to display_doctors")
    
    # Step 6: Collect appointment info
    print("\n" + "-" * 70)
    print("Step 6: Collect appointment info")
    print("-" * 70)
    
    result = handle_collect_appointment_info({
        "provider_id": "DR001",
        "appointment_datetime": "2025-02-15 10:00",
        "appointment_type": "New Patient Visit"
    }, session)
    print(f"Result: {result.message}")
    print(f"Stage: {session.stage.value} (should be confirmation)")
    assert session.stage == ConversationStage.CONFIRMATION
    assert session.appointment_selected == True
    print("✓ Stage advanced to CONFIRMATION")
    print("✓ Appointment marked as selected")
    
    # Final validation
    print("\n" + "=" * 70)
    print("Final Validation")
    print("=" * 70)
    
    print("\nCollected patient data:")
    filled_data = session.patient.get_filled_fields()
    for key, value in filled_data.items():
        print(f"  • {key}: {value}")
    
    # Verify all required fields are present
    assert session.patient.first_name == "Maria"
    assert session.patient.last_name == "Silva"
    assert session.patient.date_of_birth == "1985-05-15"
    assert session.patient.payer_name == "Unimed"
    assert session.patient.insurance_id == "12345-67890"
    assert session.patient.chief_complaint == "Routine checkup and blood pressure monitoring"
    assert session.patient.street == "Avenida Paulista, 1578"
    assert session.patient.city == "São Paulo"
    assert session.patient.state == "SP"
    assert session.patient.cep == "01310-200"
    assert session.patient.provider_id == "DR001"
    assert session.patient.appointment_datetime == "2025-02-15 10:00"
    
    print("\n✓ All fields validated successfully")
    print("✓ State machine enforced proper flow")
    print("✓ Progressive data collection working")
    print("✓ Structured outputs validated with Pydantic")
    
    print("\n" + "=" * 70)
    print("All Phase 2 tests passed! ✓")
    print("=" * 70)

if __name__ == "__main__":
    try:
        test_conversation_flow_with_state_machine()
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
