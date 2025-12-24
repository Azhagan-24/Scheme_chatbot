# 🗄️ Government Schemes Database

Comprehensive collection of Indian government schemes exported from MongoDB Atlas.

## 📊 Overview
- **Total Schemes**: 841
- **Government Types**: 2 (TN State + Central)
- **Categories**: 5 per government type
- **Export Date**: July 26, 2025
- **Format**: JSON with metadata

## 📁 Folder Structure

```
database/
├── index.json                     # Main index with overview
├── export_summary.json           # Detailed export report
├── TN_government/                 # Tamil Nadu State Schemes (391)
│   ├── README.md
│   ├── TN_government_agriculture_schemes.json    (107 schemes)
│   ├── TN_government_education_schemes.json      (57 schemes)
│   ├── TN_government_employment_schemes.json     (71 schemes)
│   ├── TN_government_housing_schemes.json        (83 schemes)
│   └── TN_government_medical_schemes.json        (73 schemes)
└── central_government/            # Central Government Schemes (450)
    ├── README.md
    ├── central_government_agriculture_schemes.json   (84 schemes)
    ├── central_government_education_schemes.json     (101 schemes)
    ├── central_government_employment_schemes.json    (80 schemes)
    ├── central_government_housing_schemes.json       (108 schemes)
    └── central_government_medical_schemes.json       (77 schemes)
```

## 🎯 Categories Breakdown

### TN Government (391 schemes)
- 🌾 **Agriculture**: 107 schemes - Farming subsidies, equipment, insurance
- 🎓 **Education**: 57 schemes - Scholarships, laptops, educational aid
- 💼 **Employment**: 71 schemes - Job training, skill development
- 🏠 **Housing**: 83 schemes - Housing loans, construction assistance
- 🏥 **Medical**: 73 schemes - Health insurance, medical support

### Central Government (450 schemes)
- 🌾 **Agriculture**: 84 schemes - PM-KISAN, crop insurance, irrigation
- 🎓 **Education**: 101 schemes - National scholarships, digital literacy
- 💼 **Employment**: 80 schemes - MGNREGA, skill development programs
- 🏠 **Housing**: 108 schemes - PM Awas Yojana, rural housing
- 🏥 **Medical**: 77 schemes - Ayushman Bharat, health coverage

## 📋 Data Schema

Each scheme contains:
```json
{
  "_id": "MongoDB ObjectId",
  "scheme_name": "Name of the scheme",
  "benefits": "Description of benefits provided",
  "category": "Education/Medical/Agriculture/Housing/Employment",
  "eligibility": {
    "age": "Age criteria",
    "income_below": "Income limit",
    "caste": "Caste criteria", 
    "profession": "Professional criteria"
  },
  "how_to_apply": "Application process details",
  "language": "Supported languages",
  "last_updated": "Last update date",
  "official_link": "Government portal link",
  "required_documents": ["List of required documents"],
  "scraped_date": "Data collection timestamp",
  "source": "Data source information",
  "state": "State/National coverage"
}
```

## 🔍 Key Features

- ✅ **Comprehensive Coverage**: Both state and central schemes
- ✅ **Structured Data**: JSON format with metadata
- ✅ **Category Organization**: 5 major categories per government
- ✅ **Rich Details**: Eligibility, benefits, documents, links
- ✅ **Up-to-date**: Recently scraped and verified data
- ✅ **Multi-language**: English and regional language support

## 🚀 Usage Examples

### Load TN Education Schemes
```python
import json
with open('TN_government/TN_government_education_schemes.json', 'r') as f:
    tn_education = json.load(f)
    schemes = tn_education['schemes']
```

### Get Scheme Count by Category
```python
with open('index.json', 'r') as f:
    index = json.load(f)
    for file_info in index['files']:
        print(f"{file_info['collection']}: {file_info['scheme_count']} schemes")
```

## 📖 Documentation

- Each folder contains a detailed README with specific information
- `index.json` provides complete file overview and statistics
- `export_summary.json` contains detailed export logs and metadata

## 🔧 Export Information

- **Source**: MongoDB Atlas Cloud Database
- **Export Tool**: Custom Python exporter with MongoDB integration
- **JSON Encoding**: Handles ObjectId and datetime serialization
- **Verification**: All 841 schemes successfully exported and verified
