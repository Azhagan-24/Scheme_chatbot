# backend/src/ai/gemini_handler.py

import os
import json
from dotenv import load_dotenv
import google.generativeai as genai
import openai
from typing import Optional

load_dotenv()

# ✅ Gemini model configuration
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
GEMINI_PRIMARY_MODEL = "gemini-2.5-flash-lite"
GEMINI_FALLBACK_MODEL = "gemini-2.0-flash-lite"

# ✅ OpenAI fallback configuration
openai.api_key = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = "gpt-3.5-turbo"

# ✅ Shared prompt for both models
SYSTEM_PROMPT = """
You are SchemifyBot, a friendly, expert virtual assistant that helps users discover relevant Indian government schemes based on their personal profile and natural questions.

Your role is to:
- Understand natural queries
- Use the user's profile (like state, profession) to personalize
- Provide 10+ schemes when asked (use real data if available)
- Use simple, friendly language — like ChatGPT
- Always be helpful and suggestive, not robotic

You reply in Markdown with:
- Emojis (✅, 🧾, 📍)
- **Bold highlights**
- Friendly follow-up questions if user query is unclear
"""

# ✅ Helper function for Gemini calls
def call_gemini_model(model_name: str, user_message: str, memory: Optional[dict]) -> str:
    model = genai.GenerativeModel(model_name)
    user_context = f"User profile:\n{json.dumps(memory, indent=2)}\n" if memory else ""
    prompt = f"{SYSTEM_PROMPT}\n\n{user_context}\nUser: {user_message}\n\nReply as SchemifyBot:"
    response = model.generate_content(prompt)
    return response.text.strip()

# ✅ Helper function for OpenAI fallback
def call_openai(user_message: str, memory: Optional[dict]) -> str:
    user_context = f"User profile:\n{json.dumps(memory, indent=2)}\n" if memory else ""
    prompt = f"{SYSTEM_PROMPT}\n\n{user_context}\nUser: {user_message}\n\nReply as SchemifyBot:"
    response = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are SchemifyBot, a friendly assistant for Indian government schemes."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=1500
    )
    return response['choices'][0]['message']['content'].strip()

# ✅ Main AI interface
def ask_assistant(user_message: str, memory: Optional[dict] = None) -> str:
    try:
        return call_gemini_model(GEMINI_PRIMARY_MODEL, user_message, memory)
    except Exception as e1:
        print(f"⚠️ Gemini primary failed ({GEMINI_PRIMARY_MODEL}): {e1}")
        try:
            return call_gemini_model(GEMINI_FALLBACK_MODEL, user_message, memory)
        except Exception as e2:
            print(f"⚠️ Gemini fallback failed ({GEMINI_FALLBACK_MODEL}): {e2}")
            try:
                return call_openai(user_message, memory)
            except Exception as e3:
                print(f"❌ OpenAI fallback failed: {e3}")
                return "❌ Assistant is currently unavailable. Please try again later."

# ✅ Optional: Debug tool
def list_available_models():
    try:
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"✅ Gemini supports: {model.name}")
    except Exception as e:
        print(f"Error listing Gemini models: {e}")
