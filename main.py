"""Terminal-based conversation with OpenAI health assistant."""

from openai_lib import ConversationHistory, send_message
from system_prompt import system_prompt


def main():
    """Run the main conversation loop."""
    
    conversation = ConversationHistory(system_prompt=system_prompt)
    
    print("=== Health AI Assistant ===")
    print("Type 'exit' to end the conversation.\n")
    print("Assistant: Hello! How can I assist you with your health today? Do you need to schedule an appointment? 😊")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() == "exit":
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        # Add user message to history
        conversation.add_user_message(user_input)
        
        # Get assistant response
        print("Assistant: ", end="", flush=True)
        response = send_message(conversation.get_messages())
        print(response)
        
        # Add assistant response to history
        conversation.add_assistant_message(response)
        print()


if __name__ == "__main__":
    main()
