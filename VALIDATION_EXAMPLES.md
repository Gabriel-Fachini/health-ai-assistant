# Failed Validation Examples and Impact

This document provides concrete examples of how validation failures work in the Health AI Assistant and explains the inconsistency issue mentioned in the PR review.

## The Issue

The `validate_function_args` function in `functions/patient_handlers.py` has an inconsistency:
- **On success**: Returns `validated.model_dump(exclude_none=True)` - excludes fields with `None` values
- **On failure**: Returns the original `args` dict - includes all fields, even those with `None` values

This inconsistency means downstream code receives dictionaries with different structures depending on whether validation succeeded or failed.

## Example 1: Name Validation Failure

### Scenario
A user provides a name that's too short (less than 2 characters):

```python
args = {
    "first_name": "J",  # Invalid: too short (< 2 chars)
    "last_name": "Doe",
    "date_of_birth": None
}
```

### What Happens

**Validation fails** because first_name must be at least 2 characters.

```python
validated_args, error = validate_function_args(args, Patient)

# validated_args = {
#     "first_name": "J",
#     "last_name": "Doe", 
#     "date_of_birth": None  # ← None is included!
# }
# error = "Validation error: first_name: Name must be at least 2 characters"
```

**If validation had succeeded**:

```python
args_success = {
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": None
}

validated_args, error = validate_function_args(args_success, Patient)

# validated_args = {
#     "first_name": "John",
#     "last_name": "Doe"
#     # date_of_birth is excluded! ← Inconsistency
# }
# error = None
```

### Impact on the Project

When this validated data is used to update the patient object:

```python
# In collect_patient_info function (line ~170):
validated_args, error = validate_function_args(args, Patient)

if error:
    # Patient gets updated with the ORIGINAL args including None values
    session_manager.current_patient.update(**validated_args)
    # This could overwrite existing valid data with None!
else:
    # Patient gets updated with CLEANED args without None values
    session_manager.current_patient.update(**validated_args)
```

**Real-world scenario**:
1. User first provides: `{"first_name": "John", "last_name": "Doe"}` → Success, patient has both names
2. Later, user updates with invalid data: `{"first_name": "J", "date_of_birth": None}` → Failure
3. The patient object gets updated with `{"first_name": "J", "date_of_birth": None}`
4. The `None` for `date_of_birth` might overwrite existing data or create unexpected behavior

## Example 2: Date Format Validation Failure

### Scenario
User provides an incorrectly formatted date:

```python
args = {
    "first_name": "Maria",
    "last_name": None,
    "date_of_birth": "15/05/1990"  # Invalid: wrong format (should be YYYY-MM-DD)
}
```

### What Happens

```python
validated_args, error = validate_function_args(args, Patient)

# validated_args = {
#     "first_name": "Maria",
#     "last_name": None,  # ← None is included!
#     "date_of_birth": "15/05/1990"
# }
# error = "Validation error: date_of_birth: Date of birth must be in YYYY-MM-DD format"
```

**If validation had succeeded**:

```python
args_success = {
    "first_name": "Maria",
    "last_name": None,
    "date_of_birth": "1990-05-15"
}

validated_args, error = validate_function_args(args_success, Patient)

# validated_args = {
#     "first_name": "Maria",
#     "date_of_birth": "1990-05-15"
#     # last_name is excluded! ← Inconsistency
# }
```

## Example 3: CEP (Brazilian Postal Code) Validation Failure

### Scenario
User provides an invalid CEP:

```python
args = {
    "street": "Rua das Flores, 123",
    "city": "São Paulo",
    "state": "SP",
    "cep": "ABC"  # Invalid: must be 8 digits
}
```

### What Happens

```python
validated_args, error = validate_function_args(args, Patient)

# validated_args = {
#     "street": "Rua das Flores, 123",
#     "city": "São Paulo",
#     "state": "SP",
#     "cep": "ABC"
# }
# error = "Validation error: cep: CEP deve ter 8 dígitos"
```

The function returns the original invalid CEP instead of excluding it or cleaning it up.

## Example 4: State Validation Failure with Mixed Valid/Invalid Data

### Scenario
User provides a mix of valid and invalid data:

```python
args = {
    "street": "Av. Paulista, 1000",
    "city": "São Paulo",
    "state": "XX",  # Invalid: not a valid Brazilian state
    "cep": "01310-100",
    "insurance_id": None
}
```

### What Happens

```python
validated_args, error = validate_function_args(args, Patient)

# validated_args = {
#     "street": "Av. Paulista, 1000",
#     "city": "São Paulo",
#     "state": "XX",
#     "cep": "01310-100",
#     "insurance_id": None  # ← None is included!
# }
# error = "Validation error: state: Estado deve ser uma UF válida (ex: SP, RJ, MG)"
```

**If validation had succeeded** with `state: "SP"`:

```python
validated_args = {
    "street": "Av. Paulista, 1000",
    "city": "São Paulo",
    "state": "SP",
    "cep": "01310-100"
    # insurance_id is excluded! ← Inconsistency
}
```

## Consequences for the Project

### 1. **Data Integrity Issues**
- Failed validation can accidentally include `None` values in updates
- `None` values might overwrite existing valid data in the patient object

### 2. **Inconsistent Behavior**
- Success and failure paths return different data structures
- Makes debugging harder - same field can be present or absent depending on validation outcome

### 3. **Potential Bugs in Error Handling**
- Code that expects consistent structure might break
- Error recovery logic might behave unpredictably

### 4. **LLM Context Pollution**
- When errors occur, the LLM receives back data with `None` values
- This can confuse the AI assistant about what data it actually collected

## Recommended Fix

Apply consistent `exclude_none` logic in both success and failure cases:

```python
def validate_function_args(args: dict, model_class) -> Tuple[dict, Optional[str]]:
    """Validate function arguments against a Pydantic model."""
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
        
        # Apply same exclude_none logic for consistency
        cleaned_args = {key: value for key, value in args.items() if value is not None}
        return cleaned_args, f"Validation error: {error_str}"
```

This ensures that both paths return dictionaries with the same structure (no `None` values), making the behavior predictable and preventing accidental data overwrites.
