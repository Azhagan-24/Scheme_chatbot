"""
Configuration file for Government Schemes Chatbot
Handles environment variables and application settings
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Configuration class for the chatbot application
    """
    
    # MongoDB Configuration
    MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'gov_chatbot')
    MONGODB_COLLECTION = os.getenv('MONGODB_COLLECTION', 'schemes')
    
    # Flask Configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')
    
    # Web Scraping Configuration
    SCRAPER_DELAY = int(os.getenv('SCRAPER_DELAY', '1'))
    MAX_PAGES = int(os.getenv('MAX_PAGES', '5'))
    USER_AGENT = os.getenv('USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/chatbot.log')
    
    # API Keys (if needed)
    GOVERNMENT_API_KEY = os.getenv('GOVERNMENT_API_KEY', '')
    TRANSLATOR_API_KEY = os.getenv('TRANSLATOR_API_KEY', '')
    
    @classmethod
    def get_mongodb_config(cls):
        """
        Get MongoDB configuration as a dictionary
        """
        return {
            'uri': cls.MONGODB_URI,
            'database': cls.MONGODB_DATABASE,
            'collection': cls.MONGODB_COLLECTION
        }
    
    @classmethod
    def get_flask_config(cls):
        """
        Get Flask configuration as a dictionary
        """
        return {
            'ENV': cls.FLASK_ENV,
            'DEBUG': cls.FLASK_DEBUG,
            'SECRET_KEY': cls.SECRET_KEY
        }
    
    @classmethod
    def get_scraper_config(cls):
        """
        Get scraper configuration as a dictionary
        """
        return {
            'delay': cls.SCRAPER_DELAY,
            'max_pages': cls.MAX_PAGES,
            'user_agent': cls.USER_AGENT
        }
    
    @classmethod
    def display_config(cls):
        """
        Display current configuration (without sensitive data)
        """
        print("🔧 Current Configuration:")
        print(f"   MongoDB URI: {cls.MONGODB_URI}")
        print(f"   MongoDB Database: {cls.MONGODB_DATABASE}")
        print(f"   MongoDB Collection: {cls.MONGODB_COLLECTION}")
        print(f"   Flask Environment: {cls.FLASK_ENV}")
        print(f"   Flask Debug: {cls.FLASK_DEBUG}")
        print(f"   Scraper Delay: {cls.SCRAPER_DELAY}s")
        print(f"   Max Pages: {cls.MAX_PAGES}")
        print(f"   Log Level: {cls.LOG_LEVEL}")


# Create a global config instance
config = Config()

# For backward compatibility
MONGODB_URI = config.MONGODB_URI
MONGODB_DATABASE = config.MONGODB_DATABASE
MONGODB_COLLECTION = config.MONGODB_COLLECTION
