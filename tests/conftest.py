"""Shared pytest fixtures for the Health AI Assistant test suite."""

from unittest.mock import MagicMock, patch

import pytest

from models import Patient
from session import ConversationStage, SessionContext

# ============================================================
# SESSION AND PATIENT FIXTURES
# ============================================================


@pytest.fixture
def patient() -> Patient:
    """Create a fresh Patient instance."""
    return Patient()  # type: ignore[call-arg]


@pytest.fixture
def patient_with_info() -> Patient:
    """Create a Patient with basic personal information filled."""
    return Patient(  # type: ignore[call-arg]
        first_name="John",
        last_name="Doe",
        date_of_birth="1990-05-15",
    )


@pytest.fixture
def patient_complete() -> Patient:
    """Create a Patient with all fields filled."""
    return Patient(
        first_name="John",
        last_name="Doe",
        date_of_birth="1990-05-15",
        payer_name="Blue Cross",
        insurance_id="BC123456",
        chief_complaint="Persistent headaches",
        street="Avenida Paulista, 1000",
        city="São Paulo",
        state="SP",
        cep="01310-100",
        provider_id="dr_smith",
        appointment_datetime="2026-02-10 09:00",
        appointment_type="in_person",
    )


@pytest.fixture
def system_prompt() -> str:
    """Return a minimal system prompt for testing."""
    return "You are a helpful medical receptionist."


@pytest.fixture
def session(system_prompt: str) -> SessionContext:
    """Create a fresh SessionContext at GREETING stage."""
    return SessionContext(system_prompt=system_prompt)


@pytest.fixture
def session_at_patient_info(session: SessionContext) -> SessionContext:
    """Create a SessionContext at PATIENT_INFO stage."""
    session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
    return session


@pytest.fixture
def session_at_insurance(session: SessionContext) -> SessionContext:
    """Create a SessionContext at INSURANCE stage with patient info filled."""
    session.patient.first_name = "John"
    session.patient.last_name = "Doe"
    session.patient.date_of_birth = "1990-05-15"
    session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
    session.advance_stage(ConversationStage.INSURANCE, force=True)
    return session


@pytest.fixture
def session_at_complaint(session: SessionContext) -> SessionContext:
    """Create a SessionContext at COMPLAINT stage with prior stages filled."""
    session.patient.first_name = "John"
    session.patient.last_name = "Doe"
    session.patient.date_of_birth = "1990-05-15"
    session.patient.payer_name = "Blue Cross"
    session.patient.insurance_id = "BC123456"
    session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
    session.advance_stage(ConversationStage.INSURANCE, force=True)
    session.advance_stage(ConversationStage.COMPLAINT, force=True)
    return session


@pytest.fixture
def session_at_address(session: SessionContext) -> SessionContext:
    """Create a SessionContext at ADDRESS stage with prior stages filled."""
    session.patient.first_name = "John"
    session.patient.last_name = "Doe"
    session.patient.date_of_birth = "1990-05-15"
    session.patient.payer_name = "Blue Cross"
    session.patient.insurance_id = "BC123456"
    session.patient.chief_complaint = "Persistent headaches"
    session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
    session.advance_stage(ConversationStage.INSURANCE, force=True)
    session.advance_stage(ConversationStage.COMPLAINT, force=True)
    session.advance_stage(ConversationStage.ADDRESS, force=True)
    return session


@pytest.fixture
def session_at_scheduling(session: SessionContext) -> SessionContext:
    """Create a SessionContext at SCHEDULING stage with prior stages filled."""
    session.patient.first_name = "John"
    session.patient.last_name = "Doe"
    session.patient.date_of_birth = "1990-05-15"
    session.patient.payer_name = "Blue Cross"
    session.patient.insurance_id = "BC123456"
    session.patient.chief_complaint = "Persistent headaches"
    session.patient.street = "Avenida Paulista, 1000"
    session.patient.city = "São Paulo"
    session.patient.state = "SP"
    session.patient.cep = "01310-100"
    session.advance_stage(ConversationStage.PATIENT_INFO, force=True)
    session.advance_stage(ConversationStage.INSURANCE, force=True)
    session.advance_stage(ConversationStage.COMPLAINT, force=True)
    session.advance_stage(ConversationStage.ADDRESS, force=True)
    session.advance_stage(ConversationStage.SCHEDULING, force=True)
    return session


# ============================================================
# MOCK FIXTURES FOR EXTERNAL APIS
# ============================================================


@pytest.fixture
def mock_viacep_response() -> dict:
    """Sample ViaCEP API response for CEP 01310-100."""
    return {
        "cep": "01310-100",
        "logradouro": "Avenida Paulista",
        "complemento": "de 1047 a 1865 - lado ímpar",
        "bairro": "Bela Vista",
        "localidade": "São Paulo",
        "uf": "SP",
        "ibge": "3550308",
        "gia": "1004",
        "ddd": "11",
        "siafi": "7107",
    }


@pytest.fixture
def mock_viacep(mock_viacep_response: dict):
    """Mock the ViaCEP consultar_cep function."""
    with patch("functions.patient_handlers.consultar_cep") as mock:
        mock.return_value = mock_viacep_response
        yield mock


@pytest.fixture
def mock_viacep_not_found():
    """Mock ViaCEP to raise ValueError (CEP not found)."""
    with patch("functions.patient_handlers.consultar_cep") as mock:
        mock.side_effect = ValueError("CEP 00000-000 not found")
        yield mock


@pytest.fixture
def mock_extrair_dados_endereco():
    """Mock the extrair_dados_endereco function."""
    with patch("functions.patient_handlers.extrair_dados_endereco") as mock:
        mock.return_value = {
            "street": "Avenida Paulista",
            "city": "São Paulo",
            "state": "SP",
            "cep": "01310-100",
        }
        yield mock


@pytest.fixture
def mock_show_loading():
    """Mock the show_loading spinner to avoid UI output in tests."""
    mock_spinner = MagicMock()
    mock_spinner.start = MagicMock()
    mock_spinner.stop = MagicMock()
    with patch("functions.patient_handlers.show_loading") as mock:
        mock.return_value = mock_spinner
        yield mock


@pytest.fixture
def mock_litellm_completion():
    """Mock LiteLLM completion for LLM client tests."""
    with patch("llm_client.completion") as mock:
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(
                message=MagicMock(
                    content="Hello! How can I help you today?",
                    tool_calls=None,
                )
            )
        ]
        mock.return_value = mock_response
        yield mock


@pytest.fixture
def mock_litellm_with_tool_call():
    """Mock LiteLLM completion that returns a tool call."""
    with patch("llm_client.completion") as mock:
        tool_call = MagicMock()
        tool_call.id = "call_123"
        tool_call.function.name = "collect_patient_info"
        tool_call.function.arguments = '{"first_name": "John", "last_name": "Doe"}'

        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(
                message=MagicMock(
                    content=None,
                    tool_calls=[tool_call],
                )
            )
        ]
        mock.return_value = mock_response
        yield mock
