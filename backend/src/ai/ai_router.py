# backend/src/ai/ai_router.py

import os
import json
from src.ai.gemini_handler import ask_assistant
from src.ai.mongo_query import fetch_schemes_from_db
from src.ai.response_formatter import format_scheme_response
from src.ai.memory_manager import get_profile, update_profile

def safe_parse_json(text: str) -> dict:
    """Try to extract JSON from Gemini/OpenAI string response."""
    try:
        # Sometimes model replies with "Here is the JSON:\n{...}"
        json_start = text.find("{")
        json_end = text.rfind("}") + 1
        json_str = text[json_start:json_end]
        return json.loads(json_str)
    except Exception as e:
        print(f"⚠️ Failed to parse JSON: {e}")
        return {}

def route_message(user_input: str, chat_history: list, user_memory: dict):
    # 1. Handle greetings
    if user_input.strip().lower() in ["hi", "hello", "hey"]:
        return (
            "Hi there! 👋 I'm SchemifyBot, your assistant for Indian government schemes. "
            "Which state are you from and what kind of support are you looking for?",
            user_memory
        )

    # 2. Extract filters using Gemini/OpenAI
    extract_prompt = f"""
You are SchemifyBot, a smart assistant for Indian government schemes.

Extract structured fields if possible:
- state
- profession
- category (education, employment, agriculture, etc.)
- caste
- age
- income

Respond only in raw JSON (no explanations).

User Memory:
{json.dumps(user_memory, indent=2)}

User Input:
{user_input}
"""

    try:
        model_reply = ask_assistant(extract_prompt, memory=user_memory)
        filters = safe_parse_json(model_reply)
    except Exception as e:
        print(f"⚠️ Failed to extract filters: {e}")
        filters = {}

    # 3. Update memory and persist
    user_memory.update(filters)
    update_profile(user_memory)
    chat_history.append({"role": "user", "content": user_input})

    state = user_memory.get("state")
    category = user_memory.get("category")
    profession = user_memory.get("profession")
    caste = user_memory.get("caste")
    age = user_memory.get("age")
    income = user_memory.get("income")

    # 4. Fetch matching schemes
    schemes = []
    if state and category:
        try:
            schemes = fetch_schemes_from_db(
                state=state, category=category,
                profession=profession, age=age, caste=caste, income=income
            )
        except Exception as e:
            print(f"⚠️ Mongo fetch failed: {e}")
            schemes = []

        # Fallback: local JSON if DB empty
        if not schemes:
            try:
                fallback_file = os.path.join(os.path.dirname(__file__), '../../database/central_government/central_government_education_schemes.json')
                with open(fallback_file, encoding='utf-8') as f:
                    data = json.load(f)
                    schemes = data.get("schemes", [])
            except Exception as e:
                print(f"⚠️ Local JSON fallback failed: {e}")
                schemes = []

    # 5. Format and respond if we have schemes
    if state and category and schemes:
        formatted = format_scheme_response(schemes)
        final_prompt = f"""
You are SchemifyBot, an expert virtual assistant for Indian government schemes.

User Profile:
{json.dumps(user_memory, indent=2)}

User Input:
{user_input}

Matching Schemes:
{formatted}

Now write a response in markdown with:
- A warm, personalized explanation
- Full A–Z details: ✅ Name, 🧾 Benefits, 🎯 Eligibility, 📄 Documents, 🔗 Apply link
- Emojis + friendly tone (like ChatGPT)
- End with something like: “Want help applying?” or “Would you like to see more schemes?”
"""
        try:
            reply = ask_assistant(final_prompt, memory=user_memory)
        except Exception as e:
            reply = f"❌ Assistant error: {str(e)}"

        return reply, user_memory

    # 6. Ask clarifying question if info is insufficient
    clarify_prompt = f"""
You are SchemifyBot, a helpful assistant for Indian government schemes.

User Memory:
{json.dumps(user_memory, indent=2)}

User Input:
{user_input}

You don’t yet have enough info to recommend schemes (maybe state or category is missing).
Ask a **very specific**, helpful question to guide the user next.
Always keep the tone friendly and helpful.
"""
    try:
        reply = ask_assistant(clarify_prompt, memory=user_memory)
    except Exception as e:
        reply = f"❌ Assistant error: {str(e)}"

    return reply, user_memory
