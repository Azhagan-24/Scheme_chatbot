"""
Simple utilities for government schemes chatbot
"""
import sys
import os
from pymongo import MongoClient

# Add the project root to the Python path so we can import the scraper
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

# MongoDB connection
MONGODB_URI = "mongodb+srv://dani20122005:dani20052012@cluster0.vfbz6c9.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

def load_schemes():
    """Load all schemes from database for web app"""
    try:
        client = MongoClient(MONGODB_URI)
        schemes = []
        
        # Load from all collections in both databases
        databases = ['central_government', 'TN_government']
        categories = ['agriculture', 'education', 'employment', 'housing', 'medical']
        
        for db_name in databases:
            db = client[db_name]
            for category in categories:
                try:
                    collection = db[category]
                    category_schemes = list(collection.find())
                    schemes.extend(category_schemes)
                except Exception as e:
                    print(f"Warning: Could not load {db_name}.{category}: {e}")
        
        client.close()
        print(f"Loaded {len(schemes)} schemes from database")
        return schemes
        
    except Exception as e:
        print(f"Error loading schemes from database: {e}")
        # Fallback to scraper function if database fails
        try:
            from scrape_all_government_schemes import load_schemes_for_webapp
            return load_schemes_for_webapp()
        except ImportError as e:
            print(f"Error importing scraper: {e}")
            return []

def load_agriculture_schemes():
    """Load agriculture schemes specifically"""
    try:
        client = MongoClient(MONGODB_URI)
        schemes = []
        
        # Load agriculture schemes from both databases
        central_agriculture = client.central_government.agriculture
        tn_agriculture = client.TN_government.agriculture
        
        central_schemes = list(central_agriculture.find())
        tn_schemes = list(tn_agriculture.find())
        
        schemes.extend(central_schemes)
        schemes.extend(tn_schemes)
        
        client.close()
        print(f"Loaded {len(schemes)} agriculture schemes")
        return schemes
        
    except Exception as e:
        print(f"Error loading agriculture schemes: {e}")
        return []

def get_scheme_by_name(scheme_name):
    """Get a specific scheme by name"""
    schemes = load_schemes()
    for scheme in schemes:
        if scheme.get('scheme_name', '').lower() == scheme_name.lower():
            return scheme
    return None

def get_schemes_by_category(category):
    """Get schemes by category"""
    schemes = load_schemes()
    return [s for s in schemes if s.get('category', '').lower() == category.lower()]

def get_schemes_by_state(state):
    """Get schemes by state"""
    schemes = load_schemes()
    return [s for s in schemes if state.lower() in s.get('state', '').lower()]
