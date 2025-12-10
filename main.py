"""Terminal-based conversation with OpenAI health assistant."""

import json
from openai_lib import ConversationHistory, send_message, stream_message
from system_prompt import system_prompt
import functions as functions_module
from functions import (
    PATIENT_INFO_TOOL,
    handle_collect_patient_info,
    INSURANCE_INFO_TOOL,
    handle_collect_insurance_info,
    CHIEF_COMPLAINT_TOOL,
    handle_collect_chief_complaint,
    ADDRESS_INFO_TOOL,
    handle_collect_address_info,
    APPOINTMENT_INFO_TOOL,
    handle_collect_appointment_info,
    DISPLAY_DOCTORS_TOOL,
    get_available_doctors,
    patient,
)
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


def main():
    """Run the main conversation loop with enhanced UI."""
    
    conversation = ConversationHistory(system_prompt=system_prompt)
    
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
            filled_data = patient.get_filled_fields()
            print_exit_message(filled_data)
            break
        
        if user_input.lower() == "status":
            print_section_title("Current Collected Data")
            filled_data = patient.get_filled_fields()
            if filled_data:
                print_patient_data_table(filled_data)
            else:
                print_status("No data collected yet.", status="warning")
            print()
            continue
        
        if not user_input:
            continue
        
        # Add user message to history
        conversation.add_user_message(user_input)
        
        # Show loading spinner while getting response
        spinner = show_loading("Getting response...")
        spinner.start()
        
        try:
            # Get assistant response with tools
            response_message = send_message(
                conversation.get_messages(),
                tools=[
                    PATIENT_INFO_TOOL,
                    INSURANCE_INFO_TOOL,
                    CHIEF_COMPLAINT_TOOL,
                    ADDRESS_INFO_TOOL,
                    DISPLAY_DOCTORS_TOOL,
                    APPOINTMENT_INFO_TOOL
                ]
            )
            
            spinner.stop()
            
            # Check if the assistant wants to call a function
            if response_message.tool_calls:
                # Add the assistant's message with tool calls to history
                conversation.add_assistant_with_tool_calls(response_message)
                
                # Process each tool call
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    # Execute the function
                    if function_name == "collect_patient_info":
                        result = handle_collect_patient_info(function_args)
                    elif function_name == "collect_insurance_info":
                        result = handle_collect_insurance_info(function_args)
                    elif function_name == "collect_chief_complaint":
                        result = handle_collect_chief_complaint(function_args)
                    elif function_name == "collect_address_info":
                        result = handle_collect_address_info(function_args)
                        # Display the validation message to the user immediately
                        if "[TRIGGER_DISPLAY_DOCTORS]" not in result:
                            # Address validation failed - show the error message in a panel
                            print("\n")
                            print_panel(result, title="Address Validation", style="yellow")
                        else:
                            # Address validated successfully - show success message
                            validation_msg = result.replace("[TRIGGER_DISPLAY_DOCTORS]", "").strip()
                            print("\n")
                            print_panel(validation_msg, title="Address Validation", style="green")
                            
                            # Only display doctors and appointment selection if not already selected
                            if not functions_module.appointment_already_selected:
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
                                handle_collect_appointment_info(appointment_args)
                                
                                # Update result message
                                result = f"✓ Appointment confirmed with {selection['doctor_name']} on {selection['weekday']}, {selection['appointment_datetime'].split()[0]} at {selection['display_time']}."
                            else:
                                # Appointment already selected, just confirm address update
                                result = "✓ Address updated successfully. Your appointment remains unchanged."
                    elif function_name == "display_available_doctors":
                        # Display doctors in a formatted table
                        doctors = get_available_doctors()
                        print_doctors_table(doctors)
                        result = "Doctors displayed to patient"
                    elif function_name == "collect_appointment_info":
                        result = handle_collect_appointment_info(function_args)
                    else:
                        result = f"Unknown function: {function_name}"
                    
                    # Add the function result to conversation
                    conversation.add_tool_message(tool_call.id, result)
                
                # Get a new response from the assistant after function execution
                spinner.start()
                response_message = send_message(
                    conversation.get_messages(),
                    tools=[
                        PATIENT_INFO_TOOL,
                        INSURANCE_INFO_TOOL,
                        CHIEF_COMPLAINT_TOOL,
                        ADDRESS_INFO_TOOL,
                        DISPLAY_DOCTORS_TOOL,
                        APPOINTMENT_INFO_TOOL
                    ]
                )
                spinner.stop()
            
            # Stream response with typewriter effect
            print()
            assistant_text = stream_response(
                stream_message(conversation.get_messages()),
                style="cyan",
                panel=True,
                panel_title="Assistant"
            )
            
            # Add assistant response to history
            conversation.add_assistant_message(assistant_text)
            print()
        
        except Exception as e:
            spinner.stop()
            print_status(f"Error: {str(e)}", status="error")
            print()


if __name__ == "__main__":
    main()

