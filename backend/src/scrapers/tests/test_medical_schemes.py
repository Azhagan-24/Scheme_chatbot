"""
Test Medical Schemes Database
============================
Check the medical schemes stored in MongoDB collections.
"""

import pymongo
from config import MONGODB_URI

def test_medical_schemes():
    # Connect to MongoDB
    client = pymongo.MongoClient(MONGODB_URI)
    db = client["Scheme_chatbot"]
    
    # Check Central Government Medical Schemes
    central_collection = db["central_government.medical"]
    central_count = central_collection.count_documents({})
    print(f"🏥 Central Government Medical Schemes: {central_count}")
    
    if central_count > 0:
        print("\n📋 Central Medical Schemes:")
        for scheme in central_collection.find():
            print(f"  • {scheme.get('scheme_name', 'Unknown')}")
            if scheme.get('objective'):
                print(f"    Objective: {scheme['objective'][:100]}...")
            print()
    
    # Check TN Government Medical Schemes
    tn_collection = db["TN_government.medical"]
    tn_count = tn_collection.count_documents({})
    print(f"🏥 Tamil Nadu Medical Schemes: {tn_count}")
    
    if tn_count > 0:
        print("\n📋 Tamil Nadu Medical Schemes:")
        for scheme in tn_collection.find():
            print(f"  • {scheme.get('scheme_name', 'Unknown')}")
            if scheme.get('objective'):
                print(f"    Objective: {scheme['objective'][:100]}...")
            print()
    
    print(f"\n🎉 Total Medical Schemes: {central_count + tn_count}")
    
    client.close()

if __name__ == "__main__":
    test_medical_schemes()
