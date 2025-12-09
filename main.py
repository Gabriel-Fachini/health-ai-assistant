"""Terminal-based conversation with OpenAI health assistant."""

import json
from openai_lib import ConversationHistory, send_message
from system_prompt import system_prompt
from functions import (
    PATIENT_INFO_TOOL,
    handle_collect_patient_info,
    INSURANCE_INFO_TOOL,
    handle_collect_insurance_info,
    patient,
)


def print_patient_data():
    """Print the currently collected patient data."""
    filled_fields = patient.get_filled_fields()
    if not filled_fields:
        print("No data collected yet.")
    else:
        for key, value in filled_fields.items():
            print(f"  {key}: {value}")


def main():
    """Run the main conversation loop."""
    
    conversation = ConversationHistory(system_prompt=system_prompt)
    
    print("=== Health AI Assistant ===")
    print("Type 'exit' to end the conversation.")
    print("Type 'status' to view collected patient data.\n")
    print("Assistant: Hello! How can I assist you with your health today? Do you need to schedule an appointment? 😊")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() == "exit":
            print("\n=== Final Collected Data ===")
            print_patient_data()
            print("\nGoodbye!")
            break
        
        if user_input.lower() == "status":
            print("\n=== Current Collected Data ===")
            print_patient_data()
            print()
            continue
        
        if not user_input:
            continue
        
        # Add user message to history
        conversation.add_user_message(user_input)
        
        # Get assistant response with tools
        response_message = send_message(
            conversation.get_messages(),
            tools=[PATIENT_INFO_TOOL, INSURANCE_INFO_TOOL]
        )
        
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
                else:
                    result = f"Unknown function: {function_name}"
                
                # Print collected data for debugging
                print(f"\n[DEBUG] Collected: {function_args}")
                
                # Add the function result to conversation
                conversation.add_tool_message(tool_call.id, result)
            
            # Get a new response from the assistant after function execution
            response_message = send_message(
                conversation.get_messages(),
                tools=[PATIENT_INFO_TOOL, INSURANCE_INFO_TOOL]
            )
        
        # Display assistant response
        print("Assistant: ", end="", flush=True)
        assistant_text = response_message.content or ""
        print(assistant_text)
        
        # Add assistant response to history
        conversation.add_assistant_message(assistant_text)
        print()


if __name__ == "__main__":
    main()
