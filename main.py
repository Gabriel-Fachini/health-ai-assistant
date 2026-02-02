"""Terminal-based conversation with OpenAI health assistant."""

import json
import logging
from llm_client import send_message, stream_message
from system_prompt import system_prompt
from session import SessionContext, ConversationStage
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


def get_stage_guidance_message(session: SessionContext) -> str:
    """Generate guidance message based on current conversation stage.
    
    Args:
        session: Current session context with stage information
        
    Returns:
        Guidance message to help LLM stay on track
    """
    stage = session.stage
    
    if stage == ConversationStage.GREETING:
        return "CURRENT STAGE: GREETING - Start the conversation warmly and explain you'll help schedule an appointment."
    
    elif stage == ConversationStage.PATIENT_INFO:
        missing = session.get_missing_fields()
        if missing:
            return f"CURRENT STAGE: PATIENT_INFO - Collect: {', '.join(missing)}. Do NOT move to insurance until you have first_name, last_name, and date_of_birth."
        return "CURRENT STAGE: PATIENT_INFO - All patient info collected. You can move to insurance information."
    
    elif stage == ConversationStage.INSURANCE:
        missing = session.get_missing_fields()
        if missing:
            return f"CURRENT STAGE: INSURANCE - Collect: {', '.join(missing)}. Do NOT move to chief complaint until you have payer_name."
        return "CURRENT STAGE: INSURANCE - Insurance info collected. You can move to chief complaint."
    
    elif stage == ConversationStage.COMPLAINT:
        missing = session.get_missing_fields()
        if missing:
            return "CURRENT STAGE: COMPLAINT - Collect the patient's reason for visit. Do NOT move to address until you have chief_complaint."
        return "CURRENT STAGE: COMPLAINT - Chief complaint collected. You can move to address."
    
    elif stage == ConversationStage.ADDRESS:
        missing = session.get_missing_fields()
        if missing:
            return f"CURRENT STAGE: ADDRESS - Collect: {', '.join(missing)}. Do NOT move to scheduling until you have all address fields."
        return "CURRENT STAGE: ADDRESS - Complete address collected. You can move to appointment scheduling."
    
    elif stage == ConversationStage.SCHEDULING:
        missing = session.get_missing_fields()
        if missing:
            return "CURRENT STAGE: SCHEDULING - Display doctors and help patient select appointment. Do NOT move to confirmation until appointment is scheduled."
        return "CURRENT STAGE: SCHEDULING - Appointment scheduled. You can provide final confirmation."
    
    elif stage == ConversationStage.CONFIRMATION:
        return "CURRENT STAGE: CONFIRMATION - Provide complete appointment summary and thank the patient."
    
    return ""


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
    
    # Advance from GREETING to PATIENT_INFO stage after initial greeting
    session.advance_stage(ConversationStage.PATIENT_INFO)
    logger.info("Advanced to PATIENT_INFO stage after greeting")
    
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
        
        # Generate stage guidance for the LLM
        stage_guidance = get_stage_guidance_message(session)
        
        # Add stage guidance as a system message (temporary, not saved to history)
        messages_with_guidance = session.conversation.get_messages().copy()
        if stage_guidance:
            # Insert stage guidance right after the initial system prompt (index 1)
            # to maintain predictable message ordering
            messages_with_guidance.insert(1, {
                "role": "system",
                "content": stage_guidance
            })
            logger.info(f"Stage guidance: {stage_guidance}")
        
        # Show loading spinner while getting response
        spinner = show_loading("Getting response...")
        spinner.start()
        
        try:
            # Get assistant response with tools and stage guidance
            response_message = send_message(
                messages_with_guidance,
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
                # Generate fresh stage guidance (stage may have changed)
                stage_guidance = get_stage_guidance_message(session)
                messages_with_guidance = session.conversation.get_messages().copy()
                if stage_guidance:
                    # Insert stage guidance right after the initial system prompt (index 1)
                    # to maintain predictable message ordering
                    messages_with_guidance.insert(1, {
                        "role": "system",
                        "content": stage_guidance
                    })
                
                spinner.start()
                response_message = send_message(
                    messages_with_guidance,
                    tools=ALL_TOOLS
                )
                spinner.stop()
            
            # Display assistant response
            # Use the response from send_message directly to avoid redundant LLM call
            # and ensure stage guidance is consistently applied
            print()
            if response_message.content:
                # Use the content we already got from send_message (with stage guidance applied)
                assistant_text = response_message.content
                # Display with panel for consistent UX
                print_panel(assistant_text, title="Assistant", style="cyan")
            else:
                # Fallback: stream with guidance if no content (shouldn't happen normally)
                assistant_text = stream_response(
                    stream_message(messages_with_guidance),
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

