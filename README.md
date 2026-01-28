# Health AI Assistant 🏥

An intelligent, conversational AI agent for medical appointment scheduling that provides a natural, human-like interaction experience. Built with OpenAI's GPT-4 and integrated with Google Maps for address validation.

## 📋 Overview

This Health AI Assistant simulates a professional medical receptionist, guiding patients through the appointment booking process in a structured yet conversational manner. The agent collects patient information, validates addresses, presents available doctors and time slots, and confirms appointments - all through natural language interaction.

## ✨ Key Features

- **🤖 Intelligent Conversation Flow**: Structured data collection following a natural receptionist-patient interaction pattern
- **📍 Address Validation**: Real-time address validation using Google Maps API with support for both US and international addresses
- **👨‍⚕️ Doctor Selection**: Interactive menu system for selecting healthcare providers and appointment times
- **💾 Progressive Data Collection**: Saves information incrementally, allowing users to provide data in any format
- **🎨 Rich Terminal UI**: Beautiful, colored terminal interface with loading indicators and formatted tables
- **📊 Session Management**: Maintains conversation context and patient data throughout the interaction
- **🔍 Smart Function Calling**: Uses OpenAI's function calling capabilities to structure data collection
- **🌐 Multi-language Support**: Handles various date formats and address styles
- **🧪 Comprehensive Testing**: Includes test suites for address validation and core functionality
- **✅ Data Validation**: Pydantic-based validation for all patient data with custom validators
- **🔄 Automatic Retry**: Exponential backoff retry mechanism for API failures (rate limits, timeouts, server errors)
- **🌍 Provider-Agnostic**: LiteLLM integration allows switching between OpenAI, Anthropic, Google, and other providers
- **🛡️ Resilient Architecture**: Handles temporary API failures gracefully with configurable fallback models

## 📁 Project Structure

```
health-ai-assistant/
├── main.py                     # Main application entry point
├── openai_lib.py              # OpenAI API integration
├── google_maps_lib.py         # Google Maps validation
├── system_prompt.py           # AI agent system instructions
├── session.py                 # Session and context management
├── models.py                  # Data models (Patient, etc.)
├── ui.py                      # Terminal UI components
├── config.py                  # Configuration management
├── mock_data.py               # Mock doctors and appointment data
├── functions/
│   ├── __init__.py           # Function registry
│   └── patient_handlers.py   # Patient data collection handlers
├── test_address_validation.py # Address validation tests
├── test_brazilian_address.py # Brazilian address tests
└── test_menu.py              # Menu interaction tests
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12 or higher
- Poetry (for dependency management)
- OpenAI API key
- Google Maps API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Gabriel-Fachini/health-ai-assistant.git
   cd health-ai-assistant
   ```

2. **Install dependencies using Poetry**
   ```bash
   poetry install
   ```

3. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
   
   # Optional: Configure LLM provider and model
   # LLM_MODEL=gpt-4.1-nano  # Default OpenAI model
   # LLM_MODEL=anthropic/claude-3-sonnet  # Use Anthropic Claude
   
   # Optional: Configure fallback models (comma-separated)
   # LLM_FALLBACK_MODELS=anthropic/claude-3-sonnet,gpt-4
   ```

### Running the Application

1. **Activate the Poetry shell**
   ```bash
   poetry shell
   ```

2. **Run the assistant**
   ```bash
   poetry run python main.py
   ```

Alternatively, run directly without activating the shell:
```bash
poetry run python main.py
```

## 💬 Usage

Once the application starts, you'll see a welcome message and can begin interacting with the AI assistant:

```
╭────────────────────────────────────────────────────────────╮
│ Welcome to Health AI Assistant! 🏥                         │
╰────────────────────────────────────────────────────────────╯

Hello! How can I assist you with your health today?
Do you need to schedule an appointment? 😊
```

### Special Commands

- **`status`** - View currently collected patient data
- **`exit`** - End the conversation and see collected data summary

### Conversation Flow

The assistant follows a structured flow:

1. **Patient Information** - Collects name and date of birth
2. **Insurance Details** - Gathers payer name and insurance ID
3. **Medical Information** - Asks for the reason for visit
4. **Demographics** - Collects and validates address
5. **Appointment Selection** - Shows available doctors and times
6. **Confirmation** - Summarizes and confirms the appointment

### Example Interaction

```
You: Hi, I'd like to schedule an appointment
Assistant: Great! I'll be happy to help you schedule an appointment...

You: My name is John Doe and I was born on 05/15/1990
Assistant: Perfect, thank you John! Now, can you provide your insurance...

You: I have Blue Cross, ID is BC123456
Assistant: Got it. Can you tell me what you'd like to be seen for?

You: I have a persistent headache
Assistant: I understand. Let me get your address...

You: 123 Main Street, Boston, MA 02108
✓ Address validated successfully!

[Interactive doctor selection menu appears]
Select your preferred doctor and appointment time...
```

## 🏗️ Architecture & Design

### Core Components

#### 1. **Conversation Management** (`session.py`)
- Maintains conversation history
- Manages patient data throughout the session
- Provides context for function calls

#### 2. **AI Integration** (`openai_lib.py`)
- Handles communication with OpenAI API
- Implements function calling for structured data collection
- Supports both streaming and standard responses

#### 3. **Function Handlers** (`functions/patient_handlers.py`)
- Modular function definitions for each data collection stage
- Progressive data saving
- Address validation integration

#### 4. **UI Components** (`ui.py`)
- Rich terminal interface with colors and formatting
- Loading indicators and progress feedback
- Interactive selection menus
- Data visualization tables

#### 5. **Address Validation** (`google_maps_lib.py`)
- Real-time address verification using Google Maps
- Detailed validation feedback
- Support for multiple address formats

### Data Flow

```
User Input → OpenAI API → Function Call → Handler → Session Update → UI Feedback
     ↑                                                                      ↓
     └──────────────────────── Conversation Loop ─────────────────────────┘
```

## 🧪 Testing

The project includes several test files:

### Run Address Validation Tests
```bash
poetry run python test_address_validation.py
```

### Run Brazilian Address Tests
```bash
poetry run python test_brazilian_address.py
```

### Run Menu Interaction Tests
```bash
poetry run python test_menu.py
```

## 📊 Features in Detail

### Progressive Data Collection

The assistant saves data incrementally, meaning you can provide information in any natural format:

- ✅ "John Doe, born May 15, 1990"
- ✅ "My name is John and I was born on 05/15/1990"
- ✅ "I'm John Doe" (then later) "My birthday is 05/15/1990"

All formats are understood and data is saved progressively.

### Address Validation

Addresses are validated in real-time using Google Maps API:

```
Input: "1600 Amphitheatre Parkway, Mountain View, CA"
✓ Validated: 1600 Amphitheatre Parkway, Mountain View, CA 94043, USA
```

The system provides detailed feedback for invalid or ambiguous addresses.

### Smart Error Handling

- Invalid date formats are caught and users are prompted to retry
- Network errors are gracefully handled
- Missing API keys trigger clear error messages
- Out-of-scope requests are redirected appropriately

### Natural Language Understanding

The AI understands various ways of expressing the same information:

- Date formats: MM/DD/YYYY, Month DD, YYYY, DD-MM-YYYY
- Names: "John Doe", "Doe, John", "My name is John Doe"
- Addresses: Full format, partial format with follow-up questions

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Required
OPENAI_API_KEY=sk-...
GOOGLE_MAPS_API_KEY=AIza...

# Optional (defaults shown)
OPENAI_MODEL=gpt-4.1-nano
OPENAI_TEMPERATURE=0.5
```

### Logging

Logs are written to `health_ai.log` (not shown in terminal during conversation). Configure logging level in `config.py`:

```python
def setup_logging(level: int = logging.WARNING) -> None:
    # Change to logging.INFO or logging.DEBUG for more details
```

## 🎯 Design Decisions

### Why This Architecture?

1. **Modular Function Handlers**: Each stage of data collection is a separate function, making it easy to modify or extend
2. **Progressive Saving**: Users can provide information in any order or format
3. **Session Context**: Maintains state across the conversation
4. **Rich UI**: Provides immediate feedback and enhances user experience
5. **Address Validation**: Ensures data quality and prevents errors
6. **Structured Prompting**: Guides the AI to follow a specific conversation flow

### Trade-offs

- **API Costs**: Uses OpenAI and Google Maps APIs (consider rate limits)
- **Terminal-Based**: Currently CLI-only (could be extended to web interface)
- **Mock Data**: Uses mock doctors and appointments (ready for real database integration)

## ⚠️ Known Limitations & Improvements Needed

### Current Challenges

Due to the non-deterministic nature of LLM-based agents, there are some edge cases that need attention:

#### 🔍 **Input Validation**
- **Issue**: The AI sometimes accepts malformed or incomplete data
- **Impact**: Occasionally allows invalid dates, names with special characters, or incomplete information
- **What I'd improve with more time**:
  - Add stricter regex validation for all input fields (dates, names, insurance IDs)
  - Implement data sanitization before saving to session
  - Create validation schemas using Pydantic for type safety
  - Add unit tests for each validation rule

#### 🗺️ **Google Maps API Integration**
- **Issue**: Error handling for Google Maps responses could be more robust
- **Impact**: Some edge cases (rate limits, network timeouts, ambiguous addresses) may not be handled gracefully
- **What I'd improve with more time**:
  - Add retry logic with exponential backoff for API failures
  - Better handling of rate limit errors (429 responses)
  - More detailed error messages for different failure scenarios
  - Cache validated addresses to reduce API calls
  - Implement fallback validation using address parsing libraries
  - Add comprehensive error recovery flows

#### 🤖 **Conversation Flow Consistency**
- **Issue**: Being an LLM-based system, the agent occasionally deviates from the intended script
- **Impact**: Rarely, the assistant might skip steps or ask questions out of order
- **What I'd improve with more time**:
  - Implement stricter state machine for conversation flow
  - Add validation checks before allowing progression to next stage
  - Create "guardrails" to prevent skipping required steps
  - Implement conversation flow monitoring and correction
  - Add more examples and constraints in the system prompt
  - Use structured outputs (JSON mode) for more deterministic behavior


## 📝 Assignment Context

This project was developed as a technical challenge for Assort Health, demonstrating:

- ✅ AI agent development with OpenAI
- ✅ Natural language processing and conversation design
- ✅ API integration (OpenAI, Google Maps)
- ✅ Structured data collection through function calling
- ✅ Error handling and validation
- ✅ Clean code architecture and documentation
- ✅ User experience design
- ✅ Testing and quality assurance

## 👤 Author

**Gabriel Fachini**
- Email: gabriel.fm.fachini@gmail.com
- GitHub: [@Gabriel-Fachini](https://github.com/Gabriel-Fachini)

## 📄 License

This project is part of a technical assessment and is for demonstration purposes.

## 🙏 Acknowledgments

- OpenAI for the GPT-4 API
- Google Maps for address validation services
- Assort Health for the assignment opportunity

---

**Note**: This is a demonstration project created for a technical assessment. API keys are required to run the application and should be kept secure.