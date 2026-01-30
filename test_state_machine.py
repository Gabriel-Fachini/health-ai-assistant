"""Test the state machine implementation."""

import logging
from session import SessionContext, ConversationStage
from system_prompt import system_prompt

# Setup basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_state_machine():
    """Test state machine stage transitions."""
    
    print("=" * 60)
    print("Testing State Machine Implementation")
    print("=" * 60)
    
    # Initialize session
    session = SessionContext(system_prompt=system_prompt)
    
    print(f"\n1. Initial stage: {session.stage.value}")
    assert session.stage == ConversationStage.GREETING
    print("   ✓ Starts at GREETING stage")
    
    # Test GREETING -> PATIENT_INFO transition
    print(f"\n2. Advancing to PATIENT_INFO...")
    success = session.advance_stage(ConversationStage.PATIENT_INFO)
    assert success
    assert session.stage == ConversationStage.PATIENT_INFO
    print(f"   ✓ Successfully advanced to {session.stage.value}")
    
    # Test incomplete stage detection
    print(f"\n3. Testing stage completion detection...")
    assert not session.is_stage_complete()
    print(f"   ✓ Correctly detected stage is incomplete")
    missing = session.get_missing_fields()
    print(f"   Missing fields: {missing}")
    assert "first_name" in missing
    assert "last_name" in missing
    assert "date_of_birth" in missing
    
    # Add patient info
    print(f"\n4. Adding patient information...")
    session.patient.first_name = "John"
    session.patient.last_name = "Doe"
    session.patient.date_of_birth = "1990-01-01"
    assert session.is_stage_complete()
    print(f"   ✓ Stage complete after adding required fields")
    
    # Try to skip a stage (should fail)
    print(f"\n5. Testing stage skip prevention...")
    success = session.advance_stage(ConversationStage.COMPLAINT)
    assert not success
    assert session.stage == ConversationStage.PATIENT_INFO
    print(f"   ✓ Correctly prevented skipping from PATIENT_INFO to COMPLAINT")
    
    # Advance to INSURANCE
    print(f"\n6. Advancing to INSURANCE...")
    success = session.advance_stage(ConversationStage.INSURANCE)
    assert success
    assert session.stage == ConversationStage.INSURANCE
    print(f"   ✓ Successfully advanced to {session.stage.value}")
    
    # Add insurance
    print(f"\n7. Adding insurance information...")
    assert not session.is_stage_complete()
    session.patient.payer_name = "Blue Cross"
    assert session.is_stage_complete()
    print(f"   ✓ Insurance stage complete")
    
    # Continue through stages
    print(f"\n8. Testing full flow through all stages...")
    
    # COMPLAINT
    session.advance_stage(ConversationStage.COMPLAINT)
    session.patient.chief_complaint = "Annual checkup"
    assert session.is_stage_complete()
    print(f"   ✓ COMPLAINT stage complete")
    
    # ADDRESS
    session.advance_stage(ConversationStage.ADDRESS)
    assert not session.is_stage_complete()
    session.patient.street = "Rua das Flores, 123"
    session.patient.city = "São Paulo"
    session.patient.state = "SP"
    session.patient.cep = "01310-100"
    assert session.is_stage_complete()
    print(f"   ✓ ADDRESS stage complete")
    
    # SCHEDULING
    session.advance_stage(ConversationStage.SCHEDULING)
    assert not session.is_stage_complete()
    session.patient.provider_id = "DR001"
    session.patient.appointment_datetime = "2025-12-12 09:00"
    assert session.is_stage_complete()
    print(f"   ✓ SCHEDULING stage complete")
    
    # CONFIRMATION
    session.advance_stage(ConversationStage.CONFIRMATION)
    assert session.is_stage_complete()
    print(f"   ✓ CONFIRMATION stage complete")
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_state_machine()
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
