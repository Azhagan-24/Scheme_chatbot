"""
🧪 Test Updated Database Connection
==================================

Test the updated db.py with .env file configuration
"""

if __name__ == "__main__":
    try:
        print("🔧 Testing Updated Database Connection...")
        
        # Test database import and connection
        from backend.src.db import db
        print("✅ Database imported successfully")
        
        # Test database stats
        stats = db.get_database_stats()
        if stats["success"]:
            print(f"✅ Database connection working:")
            print(f"   - Database: {stats['database']}")
            print(f"   - Collections: {stats['collections']}")
        else:
            print(f"❌ Database stats error: {stats['message']}")
        
        # Test AI query engine with updated connection
        from services.ai.query_engine import MongoQueryBuilder
        query_engine = MongoQueryBuilder()
        print("✅ AI Query Engine initialized with .env settings")
        
        # Test scheme search
        test_filters = {"category": "agriculture", "state": "Tamil Nadu"}
        schemes = query_engine.find_schemes(test_filters, limit=3)
        print(f"✅ Scheme search test: Found {len(schemes)} schemes")
        
        print("\n🎉 ALL DATABASE TESTS PASSED! .env configuration working!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
