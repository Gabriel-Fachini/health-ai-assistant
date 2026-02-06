# State Machine Flow Diagram

## Linear Stage Progression

```
┌─────────────┐
│  GREETING   │ Initial welcome message
└──────┬──────┘
       │ (auto-advance after welcome)
       ▼
┌─────────────┐
│ PATIENT_INFO│ Required: first_name, last_name, date_of_birth
└──────┬──────┘
       │ (advances when all 3 fields present)
       ▼
┌─────────────┐
│  INSURANCE  │ Required: payer_name (insurance_id optional)
└──────┬──────┘
       │ (advances when payer_name present)
       ▼
┌─────────────┐
│  COMPLAINT  │ Required: chief_complaint
└──────┬──────┘
       │ (advances when chief_complaint present)
       ▼
┌─────────────┐
│   ADDRESS   │ Required: street, city, state, cep (ALL 4)
└──────┬──────┘
       │ (advances when all 4 fields present)
       │ (triggers "display_doctors" action)
       ▼
┌─────────────┐
│ SCHEDULING  │ Required: provider_id, appointment_datetime
└──────┬──────┘
       │ (advances when appointment selected)
       ▼
┌─────────────┐
│CONFIRMATION │ Final summary (always complete)
└─────────────┘
```

## Stage Validation Logic

Each stage implements `is_stage_complete()` check:

```python
def is_stage_complete(self) -> bool:
    """Check if current stage has all required data."""
    
    if self.stage == ConversationStage.PATIENT_INFO:
        return bool(
            self.patient.first_name and 
            self.patient.last_name and 
            self.patient.date_of_birth
        )
    
    elif self.stage == ConversationStage.INSURANCE:
        return bool(self.patient.payer_name)
    
    # ... (similar checks for other stages)
```

## Stage Advancement Rules

1. **Strict Linear Progression**: Cannot skip stages
   ```python
   # ✓ Valid
   PATIENT_INFO → INSURANCE
   
   # ✗ Invalid (will be rejected)
   PATIENT_INFO → COMPLAINT
   ```

2. **Completion Required**: Must have all required fields
   ```python
   # ✓ Valid advancement
   if session.is_stage_complete():
       session.advance_stage(next_stage)
   
   # ✗ Won't advance if incomplete
   # Missing fields logged and reported
   ```

3. **Progressive Collection**: Can collect partial data
   ```python
   # Step 1: Collect partial data
   handle_collect_patient_info({"first_name": "John"})
   # Stage: PATIENT_INFO (incomplete)
   
   # Step 2: Complete the data
   handle_collect_patient_info({
       "last_name": "Doe",
       "date_of_birth": "1990-01-01"
   })
   # Stage: INSURANCE (advanced automatically)
   ```

## Handler Integration

Each handler automatically advances stages when complete:

```python
def handle_collect_patient_info(arguments: dict, session: SessionContext) -> FunctionResult:
    # 1. Validate arguments with Pydantic
    # 2. Update patient data
    # 3. Check if stage is complete
    if session.is_stage_complete():
        session.advance_stage(ConversationStage.INSURANCE)
    # 4. Return result
```

## LLM Guidance System

The conversation loop provides real-time guidance:

```python
def get_stage_guidance_message(session: SessionContext) -> str:
    stage = session.stage
    missing = session.get_missing_fields()
    
    if stage == ConversationStage.PATIENT_INFO:
        if missing:
            return f"CURRENT STAGE: PATIENT_INFO - Collect: {', '.join(missing)}"
    # ...
```

This guidance is injected as a system message before each LLM call, ensuring the LLM knows:
- Current stage
- What fields are missing
- When it can advance

## Benefits

✅ **Enforced Flow**: Cannot skip stages or collect data out of order
✅ **Progressive Collection**: Can collect partial data within a stage
✅ **Automatic Advancement**: Stages advance when requirements met
✅ **Clear Feedback**: Missing fields always known
✅ **Testable**: State machine logic independent of LLM
✅ **Maintainable**: Centralized stage logic in SessionContext
