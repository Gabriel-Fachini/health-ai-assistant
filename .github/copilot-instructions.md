# Health AI Assistant - AI Coding Agent Instructions

## Project Overview
A conversational medical appointment scheduling AI assistant built with OpenAI's GPT-4 (provider-agnostic via LiteLLM). The assistant simulates a professional receptionist, collecting patient information through natural language interaction in a structured workflow.

## Core Architecture

### Data Flow Pattern
1. **User Input** → `main.py` (conversation loop)
2. **LLM Processing** → `llm_client.py` (with retry logic)
3. **Function Calling** → `functions/patient_handlers.py` (validates & updates session)
4. **Session State** → `session.py` (maintains Patient model & conversation history)
5. **UI Feedback** → `ui.py` (rich terminal interface)

### Key Components
- **`models.py`**: Pydantic `Patient` model with field validators (2-char names, YYYY-MM-DD dates, Brazilian CEP format)
- **`session.py`**: `SessionContext` encapsulates `Patient` data + `ConversationHistory`
- **`functions/patient_handlers.py`**: Tool definitions + handler functions returning `FunctionResult`
- **`system_prompt.py`**: Defines strict conversation flow (patient info → insurance → complaint → address → appointment)
- **`llm_client.py`**: Provider-agnostic LLM client using LiteLLM with tenacity retry (3 attempts, exponential backoff)
- **`tests/`**: Comprehensive test suite with 87 automated tests using pytest, mocks for all external APIs (LiteLLM, ViaCEP, Google Maps)

## Critical Conventions

### Function Calling Architecture
All tools follow this pattern (see `functions/patient_handlers.py`):
```python
# Tool definition (OpenAI format)
EXAMPLE_TOOL = {
    "type": "function",
    "function": {
        "name": "collect_example_info",
        "description": "...",
        "parameters": {...}
    }
}

# Handler function signature
def handle_collect_example_info(args: dict, session: SessionContext) -> FunctionResult:
    # 1. Validate args with Pydantic
    validated_args, error = validate_function_args(args, ExampleInfoArgs)
    if error:
        return FunctionResult(message=error, success=False)
    
    # 2. Update session.patient (Pydantic validates on assignment)
    # 3. Return FunctionResult with message/success/trigger_action
```

### Pydantic Validation Layers
1. **Function Args**: Validated in handlers using `validate_function_args()` + Pydantic models
2. **Patient Model**: Validated on field assignment (e.g., `session.patient.first_name = "John"`)
3. **Custom Validators**: Use `@field_validator` for complex rules (CEP format, date range checks)

### LLM Provider Configuration
Uses **LiteLLM** for provider-agnostic access:
- Set `LLM_MODEL` env var: `"gpt-4.1-nano"` (OpenAI) or `"anthropic/claude-3-sonnet"` (Anthropic)
- Fallback models: `LLM_FALLBACK_MODELS="anthropic/claude-3-sonnet,gpt-4"`
- API keys detected by prefix: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.

### Brazilian Address Handling
- Use `viacep_lib.py` for CEP lookups (free API, no key required)
- Format: 8 digits, displayed as `12345-678`
- Google Maps API used only for non-Brazilian addresses
- Address validation in `functions/patient_handlers.py:handle_collect_address_info()`

## Development Workflows

### Running the Application
```bash
poetry shell              # Activate virtual environment
poetry run python main.py # Or just 'python main.py' in shell
```

### Testing
```bash
# Run all tests with pytest (87 tests, ~0.3s)
poetry run pytest

# Run with verbose output
poetry run pytest -v

# Run with coverage report
poetry run pytest --cov=. --cov-report=html

# Run specific test file
poetry run pytest tests/test_handlers.py

# Run specific test class or function
poetry run pytest tests/test_handlers.py::TestHandleCollectPatientInfo::test_collect_patient_info_success
```

### Quality Assurance
```bash
# Run linter (Ruff)
poetry run ruff check .

# Auto-fix linting issues
poetry run ruff check . --fix

# Format code
poetry run ruff format .

# Type checking (Mypy) - currently only on tests/
poetry run mypy tests/ --ignore-missing-imports

# Run pre-commit hooks manually
poetry run pre-commit run --all-files

# Install pre-commit hooks (runs automatically before commits)
poetry run pre-commit install
```

### Adding New Functions
1. Create Pydantic args model in `functions/patient_handlers.py`
2. Define tool dict with OpenAI function calling schema
3. Implement handler: `handle_<name>(args, session) -> FunctionResult`
4. Register in `functions/__init__.py`: add to `ALL_TOOLS` and `FUNCTION_HANDLERS`

### Configuration
- All config in `config.py` (reads from `.env`)
- Required keys: `OPENAI_API_KEY`, `GOOGLE_MAPS_API_KEY`
- Validate with `Config.validate()` before starting app

## Common Patterns

### Error Handling
- **LLM calls**: Automatic retry with tenacity decorator (rate limits, timeouts, 5xx errors)
- **Validation**: Return `FunctionResult(success=False, message=error)` on invalid data
- **Logging**: Use `logging.getLogger(__name__)` - logs to `health_ai.log`, not console

### UI Components
- **Panels**: Use `print_panel(message, title="Assistant")` for assistant responses
- **Tables**: `print_patient_data_table(data)` for displaying collected info
- **Spinners**: Wrap long operations with `show_loading("text").start()/.stop()`
- **Color scheme**: Defined in `ui.py:COLORS` (cyan=primary, green=success, red=error)

### Conversation Flow
The system prompt enforces strict order - don't implement features that skip steps:
1. Patient info (first/last name, DOB)
2. Insurance (payer name, ID)
3. Chief complaint
4. Address (street, city, state, CEP)
5. Appointment selection (doctor + time)

### Testing Patterns

#### Fixtures (tests/conftest.py)
Shared fixtures for consistent test data:
- **`patient()`**: Empty Patient instance
- **`patient_with_info()`**: Patient with basic info (name, DOB)
- **`patient_complete()`**: Fully populated Patient
- **`session()`**: Fresh SessionContext at GREETING stage
- **`session_at_patient_info()`**: SessionContext at PATIENT_INFO stage
- **`session_at_insurance()`**: SessionContext at INSURANCE stage with patient data

#### Mocks for External APIs
All external API calls are mocked in tests - **never make real API calls in tests**:
```python
# Mock LLM responses (conftest.py)
@pytest.fixture
def mock_llm_client(mocker):
    mock_message = MagicMock()
    mock_message.content = "Mocked response"
    mock_message.tool_calls = None
    mocker.patch("llm_client.send_message", return_value=mock_message)
    return mock_message

# Mock ViaCEP (conftest.py)
@pytest.fixture
def mock_viacep_success(mocker):
    mock_response = {"cep": "01310-100", "logradouro": "Avenida Paulista", ...}
    mocker.patch("viacep_lib.get_address_from_cep", return_value=mock_response)
    return mock_response

# Mock Google Maps (conftest.py)
@pytest.fixture
def mock_google_maps(mocker):
    mocker.patch("google_maps_lib.validate_address", return_value=True)
```

#### Writing New Tests
1. Place test files in `tests/` directory with `test_*.py` naming
2. Use fixtures from `conftest.py` for session/patient setup
3. Mock external APIs using `pytest-mock` (mocker fixture)
4. Test both success and failure cases
5. Verify `FunctionResult` structure (success, message, data)
6. Check that stage guards work correctly (can't skip stages)

## CI/CD Pipeline

### GitHub Actions (.github/workflows/ci.yml)
Automated checks run on every push and PR:
1. **Lint Job**: Ruff linting + format check
2. **Type Check Job**: Mypy on tests/ folder
3. **Test Job**: 87 pytest tests with coverage report → uploaded to Codecov

All jobs run in parallel for fast feedback (~2-3 minutes total).

### Pre-commit Hooks (.pre-commit-config.yaml)
Automatically runs before each commit:
- Ruff linting and formatting
- Mypy type checking
- Trailing whitespace removal
- YAML/TOML syntax validation
- Large file prevention
- Debug statement detection

**Install once**: `poetry run pre-commit install`

## Key Files for Reference
- **Tool pattern**: `functions/patient_handlers.py` lines 1-100
- **Session management**: `session.py`
- **Validation examples**: `models.py` field validators
- **Retry configuration**: `llm_client.py` lines 1-80
- **UI utilities**: `ui.py` (all components used in `main.py`)
- **Test fixtures and mocks**: `tests/conftest.py` (shared setup for all tests)
- **Handler tests**: `tests/test_handlers.py` (41 tests for patient_handlers.py)
- **Model validation tests**: `tests/test_models.py` (22 tests for Patient model)
- **Session/state machine tests**: `tests/test_session.py` (18 tests for SessionContext)
- **CI/CD pipeline**: `.github/workflows/ci.yml` (lint, typecheck, test jobs)
- **Code quality config**: `pyproject.toml` ([tool.ruff], [tool.mypy], [tool.pytest.ini_options])
- **Pre-commit hooks**: `.pre-commit-config.yaml` (automated quality checks)

## Do Not
- Change conversation flow order (dictated by `system_prompt.py`)
- Remove Pydantic validation - it prevents malformed data
- Bypass tenacity retry decorators on external API calls
- Use print() statements - use `ui.py` functions or logging
- Hardcode API keys - always use `config.py` + `.env`
- Make real API calls in tests - always use mocks from `tests/conftest.py`
- Skip pre-commit hooks or CI checks - they ensure code quality
- Commit code that fails `pytest`, `ruff check`, or `mypy` on tests/
