# backend/src/ai/memory_manager.py

# In-memory profile storage (simple version)
user_profile = {
    "name": None,
    "state": None,
    "profession": None,
    "category": None,
    "age": None
}

def get_profile():
    return user_profile

def update_profile(new_data: dict):
    for key, value in new_data.items():
        if value:
            user_profile[key] = value
    return user_profile
