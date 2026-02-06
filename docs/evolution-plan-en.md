## Plan: Transforming Health AI Assistant into Professional Portfolio

The project has a solid foundation with good separation of concerns and a polished terminal UI. However, there are critical gaps in LLM reliability (no retry mechanism, no data validation, no structured outputs), lack of automated tests, and CI/CD. The strategy is to evolve the current architecture with specialized libraries (**LiteLLM + Pydantic + Tenacity**) instead of migrating to LangChain, demonstrating deeper technical expertise and a provider-agnostic architecture.

---

### Library Stack

| Library | Purpose |
|---------|---------|
| **LiteLLM** | Unified interface for multiple providers (OpenAI, Anthropic, Google, Ollama, etc.) |
| **Pydantic** | Data validation and typed models |
| **Tenacity** | Retry with exponential backoff for resilience |
| **Pytest** | Automated testing |
| **Ruff** | Linting and formatting |
| **Mypy** | Static type checking |

---

### Phases

#### Phase 1: Foundation and Reliability

1. **Add Pydantic for data validation**
   - Refactor `models.py` replacing the `Patient` class with a `BaseModel` with validators
   - Use Pydantic to validate function call arguments in `main.py`
   - Add custom validators (dates, names, phone numbers)

2. **Implement retry with exponential backoff**
   - Add `tenacity` with `@retry` decorator
   - Configure `stop_after_attempt(3)` and `wait_exponential(multiplier=1, max=10)`
   - Handle specific errors: rate limiting (429), server errors (5xx), network timeout
   - **Note**: Zero additional delay during normal operation — retry only acts when there's a failure

3. **Migrate to LiteLLM (provider-agnostic)**
   - Replace direct OpenAI SDK calls with LiteLLM
   - Configure fallback between providers (e.g., OpenAI → Anthropic)
   - Maintain function calling compatibility
   - Allow provider configuration via environment variable

#### Phase 2: Robustness and Control

4. **Implement state machine for conversation flow control**
   - Create `Enum ConversationStage` in `session.py`:
     - `GREETING` → `PATIENT_INFO` → `INSURANCE` → `ADDRESS` → `SCHEDULING` → `CONFIRMATION`
   - Programmatically validate that each stage is completed before advancing
   - Add guardrails to prevent the LLM from skipping steps
   - Reduce dependency on the LLM following the system prompt correctly

5. **Add structured outputs**
   - Use Pydantic models to define expected response schemas
   - Implement automatic validation of function call arguments
   - Gracefully handle malformed LLM responses

#### Phase 3: Quality and CI/CD

6. **Add automated tests with pytest**
   - Create `tests/` folder with organized structure
   - Unit tests for handlers in `functions/patient_handlers.py`
   - Mocks for external APIs (LiteLLM, Google Maps)
   - Tests for Pydantic model validation
   - Tests for state machine transitions

7. **Configure professional CI/CD**
   - GitHub Actions (`.github/workflows/ci.yml`):
     - Linting with Ruff
     - Type checking with Mypy
     - Test execution with Pytest
     - Coverage report
   - Pre-commit hooks for automatic formatting

#### Phase 4: Final Polish

8. **Fix existing type errors**
   - Fix `ui.py` (`addresses` attribute)
   - Fix `google_maps_lib.py` (return type)
   - Ensure 100% Mypy compliance

9. **Enhance documentation (README.md)**
   - Add badges (CI status, coverage, Python version, license)
   - Create architecture diagram (Mermaid)
   - Record GIFs demonstrating the flow
   - "Tech Stack" section highlighting architectural decisions
   - Clear setup and execution instructions

---

### Architectural Decisions

| Decision | Justification |
|----------|---------------|
| **LiteLLM** instead of OpenAI SDK directly | Provider-agnostic, allows switching/fallback between providers without rewriting code |
| **Not using LangChain** | Excessive abstraction for the project scope; manual implementation demonstrates greater technical mastery |
| **Manual state machine** | More control and transparency than LangGraph; more readable code |
| **Tenacity** for retry | Lightweight, flexible, industry-standard for resilience |

---

### Implementation Order

```
[1] Pydantic ──► [2] Tenacity ──► [3] LiteLLM ──► [4] State Machine
                                                         │
[9] README ◄── [8] Fix Types ◄── [7] CI/CD ◄── [6] Tests ◄── [5] Structured Outputs
```

---

### Success Criteria

- [ ] Application resilient to temporary API failures
- [ ] Robust validation of all input data
- [ ] Support for multiple LLM providers
- [ ] Conversation flow controlled by state machine
- [ ] Test coverage > 80%
- [ ] Functional CI/CD with all checks passing
- [ ] Professional README with visual documentation
