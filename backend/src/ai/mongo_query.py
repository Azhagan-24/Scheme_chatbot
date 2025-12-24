# backend/src/ai/mongo_query.py

from src.db import db  # ✅ Your existing db.py class
from pymongo.collection import Collection


def determine_collection(state: str, category: str) -> Collection:
    """
    Dynamically selects the correct MongoDB collection based on state and category.
    Falls back to db.schemes if no match found.
    """
    try:
        if not state or not category:
            return db.schemes

        # Normalize state name to key
        state_key = "TN" if "tamil" in state.lower() else "central"
        collection_name = f"{state_key}_government.{category.lower()}"

        return db.db.get_collection(collection_name)
    except Exception as e:
        print(f"⚠️ Error determining collection: {e}")
        return db.schemes


def fetch_schemes_from_db(state=None, category=None, profession=None, age=None, limit=10):
    """
    Fetches matching schemes from MongoDB based on filters.
    Dynamically switches to collection like TN_government.education.
    """
    try:
        collection = determine_collection(state, category)
        query = {}

        # Apply filters if present
        if profession:
            query["eligibility.profession"] = {"$regex": profession, "$options": "i"}
        if age:
            query["eligibility.age"] = {"$lte": age}
        # Add other filters if needed

        results = list(collection.find(query).limit(limit))

        for scheme in results:
            if "_id" in scheme:
                scheme["_id"] = str(scheme["_id"])

        return results

    except Exception as e:
        print(f"❌ Failed to fetch schemes: {e}")
        return []
