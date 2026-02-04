# Health AI Assistant 🏥

[![CI](https://github.com/Gabriel-Fachini/health-ai-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/Gabriel-Fachini/health-ai-assistant/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/Gabriel-Fachini/health-ai-assistant/branch/main/graph/badge.svg)](https://codecov.io/gh/Gabriel-Fachini/health-ai-assistant)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An intelligent, conversational AI agent for medical appointment scheduling that provides a natural, human-like interaction experience. Built with a provider-agnostic LLM architecture using LiteLLM, featuring robust data validation with Pydantic, and resilient API handling via Tenacity.

## 📋 Overview

This Health AI Assistant simulates a professional medical receptionist, guiding patients through the appointment booking process in a structured yet conversational manner. The agent collects patient information, validates addresses (with ViaCEP for Brazilian addresses and Google Maps for international), presents available doctors and time slots, and confirms appointments — all through natural language interaction.

## ✨ Key Features

- **🤖 Intelligent Conversation Flow**: State machine-driven data collection following a natural receptionist-patient interaction pattern
- **🌍 Provider-Agnostic LLM**: LiteLLM integration allows switching between OpenAI, Anthropic, Google, Ollama, and other providers
- **📍 Address Validation**: Real-time validation using ViaCEP (Brazil) and Google Maps API (international)
- **👨‍⚕️ Doctor Selection**: Interactive menu system for selecting healthcare providers and appointment times
- **💾 Progressive Data Collection**: Saves information incrementally, allowing users to provide data in any format
- **🎨 Rich Terminal UI**: Beautiful colored interface with loading indicators and formatted tables
- **✅ Robust Validation**: Pydantic-based validation for all patient data with custom validators
- **🔄 Automatic Retry**: Tenacity-powered exponential backoff for API failures (rate limits, timeouts, 5xx errors)
- **🛡️ State Machine Control**: Programmatic guardrails prevent skipping steps, reducing LLM non-determinism
- **🧪 Comprehensive Testing**: 87 automated tests with pytest, mocked external APIs, and CI/CD integration

## 🛠️ Tech Stack

| Library | Purpose | Why This Choice |
|---------|---------|-----------------|
| **[LiteLLM](https://github.com/BerriAI/litellm)** | Unified LLM interface | Provider-agnostic — switch between OpenAI/Anthropic/Google without code changes |
| **[Pydantic](https://docs.pydantic.dev/)** | Data validation | Type-safe models with custom validators; catches malformed data before it reaches handlers |
| **[Tenacity](https://tenacity.readthedocs.io/)** | Retry mechanism | Industry-standard resilience; handles rate limits and transient failures gracefully |
| **[Rich](https://rich.readthedocs.io/)** | Terminal UI | Beautiful panels, tables, and spinners for professional CLI experience |
| **[Pytest](https://docs.pytest.org/)** | Testing framework | Fast execution, fixtures, mocking support; 87 tests in ~0.3s |
| **[Ruff](https://docs.astral.sh/ruff/)** | Linting & formatting | Blazing fast, replaces flake8/black/isort in one tool |
| **[Mypy](https://mypy.readthedocs.io/)** | Type checking | Catch type errors before runtime; 100% compliance across codebase |

### Architectural Decisions

| Decision | Justification |
|----------|---------------|
| **LiteLLM over direct OpenAI SDK** | Provider-agnostic; allows fallback models and easy provider switching |
| **Manual state machine over LangGraph** | More control, transparency, and readable code for this scope |
| **Pydantic over raw dicts** | Type safety, validation on assignment, clear error messages |
| **Tenacity over custom retry** | Battle-tested, configurable, handles edge cases |

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph Input
        U[User Input]
    end

    subgraph Core["Core Application"]
        M[main.py<br/>Conversation Loop]
        L[llm_client.py<br/>LiteLLM + Tenacity]
        S[session.py<br/>State Machine]
        H[patient_handlers.py<br/>Function Handlers]
    end

    subgraph Models
        P[models.py<br/>Pydantic Patient]
    end

    subgraph External["External APIs"]
        LLM[LLM Provider<br/>OpenAI/Anthropic/etc]
        CEP[ViaCEP API<br/>Brazilian Addresses]
        GM[Google Maps API<br/>International Addresses]
    end

    subgraph Output
        UI[ui.py<br/>Rich Terminal UI]
    end

    U --> M
    M --> L
    L <-->|with retry| LLM
    L --> H
    H --> S
    H --> P
    H -.->|CEP lookup| CEP
    H -.->|address validation| GM
    S --> M
    M --> UI
    UI --> U
```

### State Machine Flow

The conversation follows a strict linear progression enforced by the state machine:

```mermaid
stateDiagram-v2
    [*] --> GREETING
    GREETING --> PATIENT_INFO: auto-advance
    PATIENT_INFO --> INSURANCE: first_name + last_name + dob
    INSURANCE --> COMPLAINT: payer_name
    COMPLAINT --> ADDRESS: chief_complaint
    ADDRESS --> SCHEDULING: street + city + state + cep
    SCHEDULING --> CONFIRMATION: appointment selected
    CONFIRMATION --> [*]
```

Each stage validates required fields before allowing progression — the LLM cannot skip steps.

## 📁 Project Structure

```
health-ai-assistant/
├── main.py                      # Application entry point, conversation loop
├── llm_client.py                # LiteLLM integration with Tenacity retry
├── session.py                   # SessionContext, ConversationStage state machine
├── models.py                    # Pydantic Patient model with validators
├── ui.py                        # Rich terminal UI components
├── config.py                    # Environment configuration
├── system_prompt.py             # AI agent system instructions
├── viacep_lib.py                # Brazilian CEP address lookup
├── google_maps_lib.py           # Google Maps address validation
├── mock_data.py                 # Mock doctors and appointment data
├── functions/
│   ├── __init__.py              # Function registry (ALL_TOOLS, FUNCTION_HANDLERS)
│   └── patient_handlers.py      # Tool definitions + handler functions
├── tests/
│   ├── conftest.py              # Shared fixtures and mocks
│   ├── test_handlers.py         # Handler function tests (27 tests)
│   ├── test_models.py           # Pydantic model validation tests (31 tests)
│   ├── test_session.py          # State machine tests (17 tests)
│   └── test_llm_client.py       # LLM client tests (12 tests)
├── .github/
│   └── workflows/ci.yml         # GitHub Actions CI pipeline
├── pyproject.toml               # Poetry config, tool settings
└── LICENSE                      # MIT License
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12 or higher
- [Poetry](https://python-poetry.org/docs/#installation) for dependency management
- API keys (see Configuration)

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/Gabriel-Fachini/health-ai-assistant.git
   cd health-ai-assistant
   ```

2. **Install dependencies**

   ```bash
   poetry install
   ```

3. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your API keys:

   ```env
   # Required
   OPENAI_API_KEY=sk-...
   GOOGLE_MAPS_API_KEY=AIza...

   # Optional: LLM provider configuration
   LLM_MODEL=gpt-4.1-nano                    # Default model
   # LLM_MODEL=anthropic/claude-3-sonnet     # Use Anthropic instead
   
   # Optional: Fallback models (comma-separated)
   LLM_FALLBACK_MODELS=anthropic/claude-3-sonnet,gpt-4
   ```

### Running the Application

```bash
poetry run python main.py
```

## 💬 Usage

### Special Commands

| Command | Description |
|---------|-------------|
| `status` | View currently collected patient data |
| `exit` | End conversation and see summary |

### Conversation Flow

1. **Patient Information** — Name and date of birth
2. **Insurance Details** — Payer name and ID
3. **Chief Complaint** — Reason for visit
4. **Address** — Street, city, state, CEP (validated via ViaCEP/Google Maps)
5. **Appointment Selection** — Choose doctor and time slot
6. **Confirmation** — Review and confirm booking

### Example Interaction

```
╭─────────────────────────────────────────────────╮
│ Welcome to Health AI Assistant! 🏥              │
╰─────────────────────────────────────────────────╯

You: Hi, I'd like to schedule an appointment
Assistant: I'll be happy to help! Could you please provide your full name and date of birth?

You: My name is John Doe and I was born on 05/15/1990
Assistant: Thank you, John! Now, could you tell me about your insurance?

You: Blue Cross, ID BC123456
Assistant: Got it! What brings you in today?

You: Persistent headaches for the past week
Assistant: I understand. Let me get your address for our records...
```

## 🧪 Testing

The project includes 87 automated tests with comprehensive coverage:

```bash
# Run all tests
poetry run pytest

# Run with verbose output
poetry run pytest -v

# Run with coverage report
poetry run pytest --cov=. --cov-report=html

# Run specific test file
poetry run pytest tests/test_handlers.py
```

### Test Categories

| File | Tests | Coverage |
|------|-------|----------|
| `test_handlers.py` | 27 | Patient data collection handlers |
| `test_models.py` | 31 | Pydantic model validation |
| `test_session.py` | 17 | State machine transitions |
| `test_llm_client.py` | 12 | LLM client with retry logic |

All external APIs (LiteLLM, ViaCEP, Google Maps) are mocked in tests.

## 🔧 Development

### Code Quality

```bash
# Lint check
poetry run ruff check .

# Auto-fix linting issues
poetry run ruff check . --fix

# Format code
poetry run ruff format .

# Type checking
poetry run mypy . --ignore-missing-imports
```

### Pre-commit Hooks

```bash
# Install hooks (runs automatically before each commit)
poetry run pre-commit install

# Run manually
poetry run pre-commit run --all-files
```

### CI/CD Pipeline

GitHub Actions runs on every push and PR:

1. **Lint** — Ruff linting and format check
2. **Type Check** — Mypy static analysis
3. **Test** — Pytest with coverage → Codecov

## 📊 Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes* | — | OpenAI API key |
| `ANTHROPIC_API_KEY` | Yes* | — | Anthropic API key (if using Claude) |
| `GOOGLE_MAPS_API_KEY` | Yes | — | Google Maps Geocoding API |
| `LLM_MODEL` | No | `gpt-4.1-nano` | LiteLLM model identifier |
| `LLM_FALLBACK_MODELS` | No | — | Comma-separated fallback models |

*At least one LLM provider API key required.

### Logging

Logs are written to `health_ai.log` (not displayed in terminal):

```python
# In config.py - change logging level as needed
def setup_logging(level: int = logging.WARNING) -> None:
    ...
```

## ⚠️ Known Limitations

- **Terminal-based**: CLI-only interface (extensible to web)
- **Mock data**: Uses mock doctors/appointments (ready for database integration)
- **API costs**: Uses external APIs with rate limits (retry logic handles gracefully)

## 👤 Author

**Gabriel Fachini**

- Email: gabriel.fm.fachini@gmail.com
- GitHub: [@Gabriel-Fachini](https://github.com/Gabriel-Fachini)

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [OpenAI](https://openai.com/) for GPT models
- [Anthropic](https://www.anthropic.com/) for Claude models
- [ViaCEP](https://viacep.com.br/) for Brazilian address lookup
- [Google Maps](https://developers.google.com/maps) for international address validation
