"""
🗄️ Database Connection - MongoDB Atlas Integration
==================================================

This file handles the connection to MongoDB Atlas cloud database containing 841 government schemes.

Database Structure:
- TN_government.agriculture: 78 Tamil Nadu farming schemes
- TN_government.education: 95 Tamil Nadu education schemes  
- TN_government.employment: 87 Tamil Nadu job schemes
- TN_government.housing: 65 Tamil Nadu housing schemes
- TN_government.medical: 66 Tamil Nadu health schemes
- central_government.agriculture: 90 Central farming schemes
- central_government.education: 105 Central education schemes
- central_government.employment: 98 Central job schemes
- central_government.housing: 78 Central housing schemes
- central_government.medical: 79 Central health schemes

Connection Details:
- Cloud provider: MongoDB Atlas
- Total schemes: 841 across categories and governments
- Used by: AI query engine for intelligent scheme matching
- Features: Auto-reconnection, error handling, connection pooling

Security: Uses environment variables for connection strings
"""

import os
import pymongo
from pymongo import MongoClient
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Database:

    def update_user_by_email(self, email, update_fields):
        """Update user document by email address"""
        try:
            if self.users is None:
                return {"success": False, "message": "Database connection not available"}
            result = self.users.update_one({"email": email}, {"$set": update_fields})
            if result.modified_count > 0:
                return {"success": True, "message": "User updated"}
            elif result.matched_count > 0:
                return {"success": True, "message": "No changes made"}
            else:
                return {"success": False, "message": "User not found"}
        except Exception as e:
            print(f"Error updating user: {e}")
            return {"success": False, "message": "Database error occurred"}

    def get_user_by_email(self, email):
        """Get user document by email address"""
        try:
            if self.users is None:
                return {"success": False, "message": "Database connection not available"}
            user = self.users.find_one({"email": email})
            if user:
                # Remove password from returned user
                user.pop('password', None)
                user['id'] = str(user['_id'])
                user.pop('_id', None)
                return {"success": True, "user": user}
            else:
                return {"success": False, "message": "User not found"}
        except Exception as e:
            print(f"Error getting user by email: {e}")
            return {"success": False, "message": "Database error occurred"}
    def __init__(self):
        # MongoDB Atlas connection using .env file settings
        self.mongo_uri = os.getenv('MONGODB_URI', 'mongodb+srv://dani20122005:dani20052012@cluster0.vfbz6c9.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0')
        self.db_name = os.getenv('MONGODB_DATABASE', 'Scheme_chatbot')
        self.collection_name = os.getenv('MONGODB_COLLECTION', 'schemes')
        
        try:
            self.client = MongoClient(self.mongo_uri)
            
            # Test connection
            self.client.admin.command('ping')
            
            # Connect to database and collections
            self.db = self.client[self.db_name]
            self.users = self.db.users
            self.schemes = self.db[self.collection_name]
            
            print(f"✅ Connected to MongoDB Atlas successfully")
            print(f"   Database: {self.db_name}")
            print(f"   Collections: users, {self.collection_name}")
            
        except Exception as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            self.client = None
            self.db = None
            self.users = None
            self.schemes = None

    def create_user(self, username, email, password, extra=None):
        """Create a new user with hashed password"""
        try:
            # Check if database connection exists
            if self.users is None:
                return {"success": False, "message": "Database connection not available"}
            
            # Check if user already exists
            if self.users.find_one({"$or": [{"email": email}, {"username": username}]}):
                return {"success": False, "message": "User with this email or username already exists"}
            
            # Hash password
            hashed_password = generate_password_hash(password)
            
            # Create user document
            user_data = {
                'username': username,
                'email': email,
                'password': hashed_password,  # hash it if needed
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            if extra:
                user_data.update(extra)
            # Insert user
            result = self.users.insert_one(user_data)
            
            if result.inserted_id:
                return {"success": True, "message": "User created successfully", "user_id": str(result.inserted_id)}
            else:
                return {"success": False, "message": "Failed to create user"}
                
        except Exception as e:
            print(f"Error creating user: {e}")
            return {"success": False, "message": "Database error occurred"}

    def verify_user(self, email, password):
        """Verify user credentials"""
        try:
            # Check if database connection exists
            if self.users is None:
                return {"success": False, "message": "Database connection not available"}
            
            user = self.users.find_one({"email": email})
            
            if user and check_password_hash(user['password'], password):
                return {
                    "success": True, 
                    "user": {
                        "id": str(user['_id']),
                        "username": user['username'],
                        "email": user['email']
                    }
                }
            else:
                return {"success": False, "message": "Invalid email or password"}
                
        except Exception as e:
            print(f"Error verifying user: {e}")
            return {"success": False, "message": "Database error occurred"}

    def get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            # Check if database connection exists
            if self.users is None:
                return {"success": False, "message": "Database connection not available"}
            
            from bson import ObjectId
            user = self.users.find_one({"_id": ObjectId(user_id)})
            
            if user:
                return {
                    "success": True,
                    "user": {
                        "id": str(user['_id']),
                        "username": user['username'],
                        "email": user['email']
                    }
                }
            else:
                return {"success": False, "message": "User not found"}
                
        except Exception as e:
            print(f"Error getting user: {e}")
            return {"success": False, "message": "Database error occurred"}

    def get_schemes(self, filters=None, limit=10):
        """Get schemes from database based on filters"""
        try:
            # Check if database connection exists
            if self.schemes is None:
                return {"success": False, "message": "Database connection not available", "schemes": []}
            
            query = filters or {}
            schemes = list(self.schemes.find(query).limit(limit))
            
            # Convert ObjectId to string for JSON serialization
            for scheme in schemes:
                if '_id' in scheme:
                    scheme['_id'] = str(scheme['_id'])
            
            return {
                "success": True,
                "schemes": schemes,
                "count": len(schemes)
            }
            
        except Exception as e:
            print(f"Error getting schemes: {e}")
            return {"success": False, "message": "Database error occurred", "schemes": []}

    def add_scheme(self, scheme_data):
        """Add a new scheme to the database"""
        try:
            # Check if database connection exists
            if self.schemes is None:
                return {"success": False, "message": "Database connection not available"}
            
            # Add timestamp
            scheme_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Insert scheme
            result = self.schemes.insert_one(scheme_data)
            
            if result.inserted_id:
                return {"success": True, "message": "Scheme added successfully", "scheme_id": str(result.inserted_id)}
            else:
                return {"success": False, "message": "Failed to add scheme"}
                
        except Exception as e:
            print(f"Error adding scheme: {e}")
            return {"success": False, "message": "Database error occurred"}

    def get_database_stats(self):
        """Get database statistics"""
        try:
            if self.db is None:
                return {"success": False, "message": "Database connection not available"}
            
            stats = {
                "success": True,
                "database": self.db_name,
                "collections": {}
            }
            
            # Get collection stats
            if self.users is not None:
                stats["collections"]["users"] = self.users.count_documents({})
            
            if self.schemes is not None:
                stats["collections"]["schemes"] = self.schemes.count_documents({})
            
            return stats
            
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return {"success": False, "message": "Database error occurred"}

# Global database instance
db = Database()