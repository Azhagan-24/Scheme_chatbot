"""
Government Schemes Scrapers Package
===================================

This package contains comprehensive government scheme scrapers:

- agriculture_scrapping.py: Agriculture schemes (191 working schemes)
- education_scraper.py: Education schemes (158 working schemes)
- employment_scraper.py: Employment schemes (151 working schemes)
- medical_schemes_scraper.py: Medical/Health schemes (83 working schemes)
- housing_schemes_scraper.py: Housing schemes (191 working schemes)

Each scraper is self-contained with MongoDB Atlas integration.
Total schemes available: 774+

Organization:
- Main scrapers in root directory
- Backup files in backup/ subdirectory  
- Log files in logs/ subdirectory
"""

__version__ = "4.0.0"
__author__ = "Dani Krishnan"

# Import main scraper classes
try:
    from .agriculture_scrapping import AgricultureScraper
except ImportError:
    AgricultureScraper = None

try:
    from .education_scraper import EducationScraper
except ImportError:
    EducationScraper = None

# Note: employment_scraper.py is a script, not a class
# It contains functions but no main class to import

try:
    from .medical_schemes_scraper import MedicalSchemesScraper
except ImportError:
    MedicalSchemesScraper = None

try:
    from .housing_schemes_scraper import HousingScraper
except ImportError:
    HousingScraper = None

__all__ = [
    'AgricultureScraper',
    'EducationScraper',
    'MedicalSchemesScraper',
    'HousingScraper'
]
