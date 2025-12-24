

def get_schemes(category=None, state=None, profession=None, keyword=None, limit=15):
    """
    Try to fetch schemes from MongoDB, else fallback to exported JSON files.
    """
    try:
        from backend.src.db import scheme_collection
        filters = {}
        if category: filters['category'] = category
        if state: filters['eligibility.state'] = {'$in': [state, 'All']}
        if profession: filters['eligibility.profession'] = {'$in': [profession, 'All']}
        # Optionally add keyword search
        if keyword:
            filters['$text'] = {'$search': keyword}
        return list(scheme_collection.find(filters).limit(limit))
    except Exception:
        # Fallback to JSON
        from .scheme_json_query import query_schemes_json
        return query_schemes_json(category=category, state=state, profession=profession, keyword=keyword, limit=limit)
        return query_schemes_json(category=category, state=state, profession=profession, keyword=keyword, limit=limit)
