"""
📁 Database Exporter - Fetch All Schemes to JSON Files
=====================================================

This script connects to your MongoDB Atlas database and exports all schemes
to organized JSON files in the database/ folder.

Features:
- Fetches schemes from all databases (TN_government, central_government, etc.)
- Organizes by database and category
- Creates separate JSON files for each collection
- Includes metadata and statistics
- Handles large datasets efficiently
"""

import os
import json
import sys
from datetime import datetime
from typing import Dict, List, Any
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

# Custom JSON encoder for MongoDB objects
class MongoJSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        elif isinstance(o, datetime):
            return o.isoformat()
        return super().default(o)

# Load environment variables
load_dotenv()

class SchemeExporter:
    def __init__(self):
        """Initialize the scheme exporter with MongoDB connection"""
        self.mongo_uri = os.getenv('MONGODB_URI')
        self.client = None
        self.export_folder = "database"
        self.total_schemes = 0
        
        # Ensure export folder exists
        os.makedirs(self.export_folder, exist_ok=True)
        
    def connect_to_mongodb(self):
        """Connect to MongoDB Atlas"""
        try:
            if not self.mongo_uri:
                raise Exception("MONGODB_URI not found in environment variables")
            
            self.client = MongoClient(self.mongo_uri)
            
            # Test connection
            self.client.admin.command('ping')
            print(f"✅ Connected to MongoDB Atlas successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            return False
    
    def get_all_databases(self) -> List[str]:
        """Get list of relevant databases"""
        try:
            all_dbs = self.client.list_database_names()
            
            # Filter for scheme-related databases
            scheme_dbs = []
            for db_name in all_dbs:
                if any(keyword in db_name.lower() for keyword in ['government', 'scheme', 'tn_', 'central_']):
                    scheme_dbs.append(db_name)
            
            # Also include main database from .env
            main_db = os.getenv('MONGODB_DATABASE', 'Scheme_chatbot')
            if main_db not in scheme_dbs:
                scheme_dbs.append(main_db)
            
            print(f"📊 Found {len(scheme_dbs)} scheme databases: {scheme_dbs}")
            return scheme_dbs
            
        except Exception as e:
            print(f"❌ Error getting databases: {e}")
            return []
    
    def export_collection_to_json(self, db_name: str, collection_name: str) -> Dict[str, Any]:
        """Export a single collection to JSON file"""
        try:
            print(f"📥 Exporting {db_name}.{collection_name}...")
            
            # Get the collection
            db = self.client[db_name]
            collection = db[collection_name]
            
            # Count documents
            doc_count = collection.count_documents({})
            if doc_count == 0:
                print(f"   ⚠️  Empty collection, skipping...")
                return {"exported": False, "count": 0}
            
            # Fetch all documents
            documents = list(collection.find({}))
            
            # Create filename
            filename = f"{db_name}_{collection_name}_schemes.json"
            filepath = os.path.join(self.export_folder, filename)
            
            # Prepare export data with metadata
            export_data = {
                "metadata": {
                    "database": db_name,
                    "collection": collection_name,
                    "exported_at": datetime.now().isoformat(),
                    "total_schemes": len(documents),
                    "export_source": "MongoDB Atlas"
                },
                "schemes": documents
            }
            
            # Write to JSON file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False, cls=MongoJSONEncoder)
            
            self.total_schemes += len(documents)
            
            print(f"   ✅ Exported {len(documents)} schemes to {filename}")
            return {"exported": True, "count": len(documents), "file": filename}
            
        except Exception as e:
            print(f"   ❌ Error exporting {db_name}.{collection_name}: {e}")
            return {"exported": False, "count": 0, "error": str(e)}
    
    def export_all_schemes(self):
        """Export all schemes from all databases"""
        if not self.connect_to_mongodb():
            return False
        
        print(f"🚀 Starting comprehensive scheme export...\n")
        
        # Get all scheme databases
        databases = self.get_all_databases()
        export_summary = {
            "export_started_at": datetime.now().isoformat(),
            "databases_processed": [],
            "total_files_created": 0,
            "total_schemes_exported": 0,
            "errors": []
        }
        
        for db_name in databases:
            try:
                print(f"\n📁 Processing database: {db_name}")
                
                db = self.client[db_name]
                collections = db.list_collection_names()
                
                # Filter out system collections
                scheme_collections = [col for col in collections if not col.startswith('system.')]
                
                print(f"   Found {len(scheme_collections)} collections: {scheme_collections}")
                
                db_summary = {
                    "database": db_name,
                    "collections": [],
                    "total_schemes": 0
                }
                
                for collection_name in scheme_collections:
                    result = self.export_collection_to_json(db_name, collection_name)
                    db_summary["collections"].append({
                        "name": collection_name,
                        "exported": result["exported"],
                        "count": result["count"],
                        "file": result.get("file", ""),
                        "error": result.get("error", "")
                    })
                    
                    if result["exported"]:
                        export_summary["total_files_created"] += 1
                        db_summary["total_schemes"] += result["count"]
                    else:
                        export_summary["errors"].append(f"{db_name}.{collection_name}: {result.get('error', 'Unknown error')}")
                
                export_summary["databases_processed"].append(db_summary)
                print(f"   📊 Database {db_name}: {db_summary['total_schemes']} schemes exported")
                
            except Exception as e:
                error_msg = f"Error processing database {db_name}: {e}"
                print(f"   ❌ {error_msg}")
                export_summary["errors"].append(error_msg)
        
        # Update final summary
        export_summary["export_completed_at"] = datetime.now().isoformat()
        export_summary["total_schemes_exported"] = self.total_schemes
        
        # Save export summary
        summary_file = os.path.join(self.export_folder, "export_summary.json")
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(export_summary, f, indent=2, ensure_ascii=False, cls=MongoJSONEncoder)
        
        # Create index file
        self.create_index_file(export_summary)
        
        # Print final summary
        print(f"\n🎉 Export completed successfully!")
        print(f"📊 Summary:")
        print(f"   - Total schemes exported: {self.total_schemes}")
        print(f"   - Total files created: {export_summary['total_files_created']}")
        print(f"   - Databases processed: {len(export_summary['databases_processed'])}")
        print(f"   - Export folder: {os.path.abspath(self.export_folder)}")
        
        if export_summary["errors"]:
            print(f"   ⚠️  Errors encountered: {len(export_summary['errors'])}")
            for error in export_summary["errors"]:
                print(f"      - {error}")
        
        return True
    
    def create_index_file(self, export_summary: Dict[str, Any]):
        """Create an index.json file for easy navigation"""
        index_data = {
            "title": "Government Schemes Database Export",
            "description": "Exported scheme data from MongoDB Atlas",
            "exported_at": export_summary["export_completed_at"],
            "total_schemes": export_summary["total_schemes_exported"],
            "total_files": export_summary["total_files_created"],
            "files": []
        }
        
        # Build file index
        for db_info in export_summary["databases_processed"]:
            for col_info in db_info["collections"]:
                if col_info["exported"]:
                    index_data["files"].append({
                        "filename": col_info["file"],
                        "database": db_info["database"],
                        "collection": col_info["name"],
                        "scheme_count": col_info["count"],
                        "description": f"{col_info['count']} schemes from {db_info['database']}.{col_info['name']}"
                    })
        
        # Save index file
        index_file = os.path.join(self.export_folder, "index.json")
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index_data, f, indent=2, ensure_ascii=False, cls=MongoJSONEncoder)
        
        print(f"📋 Created index file: index.json")

def main():
    """Main function to run the export"""
    print("🗄️  MongoDB Scheme Exporter")
    print("=" * 50)
    
    exporter = SchemeExporter()
    success = exporter.export_all_schemes()
    
    if success:
        print(f"\n✅ All schemes have been exported to JSON files in the 'database/' folder")
        print(f"📁 Check the following files:")
        print(f"   - index.json (overview of all exported files)")
        print(f"   - export_summary.json (detailed export report)")
        print(f"   - *_schemes.json (individual scheme collections)")
    else:
        print(f"\n❌ Export failed. Please check your MongoDB connection and try again.")

if __name__ == "__main__":
    main()
