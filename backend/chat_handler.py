



from flask import Blueprint, request, jsonify

from src.ai.ai_router import route_message





chat_bp = Blueprint('chat', __name__)
chat_history = []
user_memory = {}

@chat_bp.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_input = data.get("message", "")
        image_filename = data.get("image", None)
        language = data.get("language", "en")
        
        print(f"[📨 Incoming message]: {user_input}")
        if image_filename:
            print(f"[🖼️ Image uploaded]: {image_filename}")
            # Add image context to the user input
            user_input += f" [Image uploaded: {image_filename}]" if user_input else f"Please analyze this image: {image_filename}"
        
        reply, updated_memory = route_message(user_input, chat_history, user_memory)
        
        # Add language context if not English
        if language != "en":
            reply = f"[Response in {language}] {reply}"
        
        print(f"[📤 Reply]: {reply}")
        return jsonify({
            "status": "success", 
            "response": reply,
            "user_profile": updated_memory
        })
    except Exception as e:
        import traceback
        print(f"[❌ Chat Error]: {e}")
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "response": "Sorry, I encountered an error processing your request."
        })
