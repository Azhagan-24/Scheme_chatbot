# backend/cli_test.py

from src.ai.ai_router import AIRouter

def main():
    print("👋 Hi! I’m SchemifyBot, your guide to government schemes. Tell me about yourself or what you need help with.")
    
    router = AIRouter()  # Use modern assistant class

    while True:
        user_input = input("You: ")
        if user_input.lower() in ['exit', 'quit', 'bye']:
            print("SchemifyBot: 👋 Goodbye! Wishing you the best.")
            break

        response = router.process_message(user_input)  # No need to manage chat_history or user_memory manually
        print(f"SchemifyBot: {response}\n")

if __name__ == "__main__":
    main()
