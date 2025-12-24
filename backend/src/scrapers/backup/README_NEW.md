# 🤖 Government Schemes Scrapers

Comprehensive collection of web scrapers for Indian government schemes across multiple categories.

## 📁 Organized Structure

### 🎯 Main Scrapers
- **`agriculture_scrapping.py`** - Agriculture schemes (191 schemes) ✅
- **`education_scraper.py`** - Education schemes (158 schemes) ✅  
- **`employment_scraper.py`** - Employment schemes (151 schemes) ✅
- **`housing_schemes_scraper.py`** - Housing schemes (191 schemes) ✅
- **`medical_schemes_scraper.py`** - Medical/Health schemes (83 schemes) ✅

### 📋 Support Files
- **`__init__.py`** - Package initialization and imports
- **`README.md`** - This documentation file

### 📁 Subdirectories
- **`backup/`** - Archived versions and backup files
- **`logs/`** - Scraping log files
- **`__pycache__/`** - Python cache files

## 🎯 Current Status

| Category | Schemes | Target | Status |
|----------|---------|--------|--------|
| Agriculture | 191 | 150+ | ✅ **COMPLETED** |
| Education | 158 | 150+ | ✅ **COMPLETED** |
| Employment | 151 | 150+ | ✅ **COMPLETED** |
| Housing | 191 | 150+ | ✅ **COMPLETED** |
| Medical | 83 | 150+ | 🔄 **IN PROGRESS** |

**Total Schemes**: 774+ across all categories

## 🗄️ Database Structure

All scrapers target MongoDB Atlas with the following structure:
```
Scheme_chatbot/
├── central_government/
│   ├── agriculture (191 schemes)
│   ├── education (158 schemes)
│   ├── employment (80 schemes)
│   ├── housing (191 schemes)
│   └── medical (83 schemes)
└── TN_government/
    ├── agriculture (191 schemes)
    ├── education (158 schemes)
    ├── employment (71 schemes)
    ├── housing (191 schemes)
    └── medical (83 schemes)
```

## 🚀 Usage

### Individual Scraper Execution
```bash
# Run specific scraper
cd scrapers/
python agriculture_scrapping.py
python education_scraper.py
python employment_scraper.py
python housing_schemes_scraper.py
python medical_schemes_scraper.py
```

### Import as Module
```python
from scrapers import AgricultureScraper, EducationScraper, MedicalSchemesScraper, HousingScraper

# Initialize scrapers
ag_scraper = AgricultureScraper()
edu_scraper = EducationScraper()
med_scraper = MedicalSchemesScraper()
house_scraper = HousingScraper()
```

## 🔧 Organization Features

1. **Backup Management**: Old versions moved to `backup/` directory
2. **Log Management**: Scraping logs moved to `logs/` directory  
3. **Duplicate Removal**: Redundant employment scrapers consolidated
4. **Consistent Naming**: Standardized file naming convention
5. **Clean Structure**: Organized for maintainability

## 📊 Achievements

- ✅ **774+ Total Schemes** collected across all categories
- ✅ **4/5 Categories** completed (150+ schemes each)
- ✅ **Clean Organization** with proper file structure
- ✅ **MongoDB Integration** with central_government & TN_government databases
- 🔄 **Medical Expansion** in progress to reach 150+ schemes

## 🎯 Next Steps

1. **Medical Sector Expansion**: Expand from 83 to 150+ schemes
2. **Quality Assurance**: Verify all scheme data completeness
3. **Performance Optimization**: Enhance scraping efficiency
4. **Documentation Updates**: Maintain comprehensive documentation

---

**Last Updated**: July 23, 2025  
**Version**: 4.0.0  
**Total Schemes**: 774+
