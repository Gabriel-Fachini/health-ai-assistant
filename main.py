"""Terminal-based conversation with OpenAI health assistant."""

import json
import logging
from llm_client import send_message, stream_message
from system_prompt import system_prompt
from session import SessionContext
from functions import ALL_TOOLS, FUNCTION_HANDLERS, get_available_doctors
from ui import (
    get_user_input,
    show_loading,
    stream_response,
    print_panel,
    print_status,
    print_header,
    print_patient_data_table,
    print_doctors_table,
    interactive_doctor_selection,
    print_welcome_message,
    print_exit_message,
    print_section_title,
)
from config import Config, setup_logging

logger = logging.getLogger(__name__)


def main():
    """Run the main conversation loop with enhanced UI."""
    
    # Setup logging (logs to file only, not shown during conversation)
    setup_logging()
    
    # Validate configuration
    try:
        Config.validate()
    except EnvironmentError as e:
        print_status(f"Configuration Error: {str(e)}", status="error")
        return
    
    logger.info("Starting Health AI Assistant")
    
    # Initialize session context
    session = SessionContext(system_prompt=system_prompt)
    
    # Print welcome message
    print_welcome_message()
    
    # Show initial greeting
    greeting = "Hello! How can I assist you with your health today? Do you need to schedule an appointment? 😊"
    print_panel(greeting, title="Assistant", style="cyan")
    
    print_header("Health AI Assistant")
    print_status("Type 'exit' to end conversation | Type 'status' to view collected data", status="info")
    print()
    
    while True:
        # Get user input with colored prompt
        user_input = get_user_input(prompt="You")
        
        # Handle special commands
        if user_input.lower() == "exit":
            filled_data = session.patient.get_filled_fields()
            logger.info(f"User exited. Collected data: {filled_data}")
            print_exit_message(filled_data)
            break
        
        if user_input.lower() == "status":
            print_section_title("Current Collected Data")
            filled_data = session.patient.get_filled_fields()
            if filled_data:
                print_patient_data_table(filled_data)
            else:
                print_status("No data collected yet.", status="warning")
            print()
            continue
        
        if not user_input:
            continue
        
        logger.info(f"User input: {user_input}")
        
        # Add user message to history
        session.conversation.add_user_message(user_input)
        
        # Show loading spinner while getting response
        spinner = show_loading("Getting response...")
        spinner.start()
        
        try:
            # Get assistant response with tools
            response_message = send_message(
                session.conversation.get_messages(),
                tools=ALL_TOOLS
            )
            
            spinner.stop()
            
            # Check if the assistant wants to call a function
            if response_message.tool_calls:
                # Add the assistant's message with tool calls to history
                session.conversation.add_assistant_with_tool_calls(response_message)
                
                # Process each tool call
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    logger.info(f"Function call: {function_name} with args: {function_args}")
                    
                    # Execute the function using registry
                    handler = FUNCTION_HANDLERS.get(function_name)
                    
                    if handler:
                        # Call handler with arguments and session context
                        function_result = handler(function_args, session)
                        result_message = function_result.message
                        trigger_action = function_result.trigger_action
                        
                        # Handle trigger actions
                        if trigger_action == "display_doctors":
                            # Display validation message
                            print("\n")
                            print_panel(result_message, title="Address Validation", style="green")
                            
                            # Only display doctors and appointment selection if not already selected
                            if not session.appointment_selected:
                                # Now display doctors and start interactive selection
                                print("\n")
                                doctors = get_available_doctors()
                                print_doctors_table(doctors)
                                
                                # Start interactive appointment selection
                                selection = interactive_doctor_selection(doctors)
                                
                                # Automatically save the appointment info
                                appointment_args = {
                                    "provider_id": selection["provider_id"],
                                    "appointment_datetime": selection["appointment_datetime"],
                                    "appointment_type": "New Patient Visit"  # Default type
                                }
                                appointment_result = FUNCTION_HANDLERS["collect_appointment_info"](
                                    appointment_args, session
                                )
                                result_message = f"✓ Appointment confirmed with {selection['doctor_name']} on {selection['weekday']}, {selection['appointment_datetime'].split()[0]} at {selection['display_time']}."
                                logger.info(f"Appointment scheduled: {appointment_result.data}")
                            else:
                                # Appointment already selected, just confirm address update
                                result_message = "✓ Address updated successfully. Your appointment remains unchanged."
                        
                        elif trigger_action is None and function_name == "collect_address_info":
                            # Address validation failed
                            print("\n")
                            print_panel(result_message, title="Address Validation", style="yellow")
                        
                        elif function_name == "display_available_doctors":
                            # Display doctors in a formatted table
                            doctors = get_available_doctors()
                            print_doctors_table(doctors)
                            result_message = "Doctors displayed to patient"
                    else:
                        result_message = f"Unknown function: {function_name}"
                        logger.error(f"Unknown function: {function_name}")
                    
                    # Add the function result to conversation
                    session.conversation.add_tool_message(tool_call.id, result_message)
                
                # Get a new response from the assistant after function execution
                spinner.start()
                response_message = send_message(
                    session.conversation.get_messages(),
                    tools=ALL_TOOLS
                )
                spinner.stop()
            
            # Stream response with typewriter effect
            print()
            assistant_text = stream_response(
                stream_message(session.conversation.get_messages()),
                style="cyan",
                panel=True,
                panel_title="Assistant"
            )
            
            # Add assistant response to history
            session.conversation.add_assistant_message(assistant_text)
            logger.info(f"Assistant response: {assistant_text[:100]}...")
            print()
        
        except Exception as e:
            spinner.stop()
            error_msg = f"Error: {str(e)}"
            print_status(error_msg, status="error")
            logger.error(error_msg, exc_info=True)
            print()


if __name__ == "__main__":
    main()

