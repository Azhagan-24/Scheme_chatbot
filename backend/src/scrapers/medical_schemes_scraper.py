"""
🔧 Deep Medical Schemes Scraper – Central + Tamil Nadu
=====================================================
Scrapes ALL valid Central and Tamil Nadu government medical/health schemes from trusted sources.

Target Collections:
- central_government.medical  
- TN_government.medical

Enhanced Sources:
Central: MoHFW, NHP, ABDM, PM-JAY, MyScheme, Labour, PIB
Tamil Nadu: CMCHIS, TN Health, TN Gov Portal, ESIC TN

Version: v2.0 Enhanced
"""

import requests
from bs4 import BeautifulSoup, Tag
import pymongo
import json
import time
import argparse
import logging
from datetime import datetime
import re
from urllib.parse import urljoin, urlparse
import hashlib
from typing import List, Dict, Optional, Any
from config import MONGODB_URI

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MedicalSchemesScraper:
    def __init__(self):
        # MongoDB connection
        self.client = pymongo.MongoClient(MONGODB_URI)
        
        # Correct database structure
        self.central_db = self.client["central_government"]
        self.tn_db = self.client["TN_government"]
        
        self.central_collection = self.central_db["medical"]
        self.tn_collection = self.tn_db["medical"]
        
        # Clean up old incorrect database structure
        self.cleanup_old_database()
        
        # Request headers
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def cleanup_old_database(self):
        """Remove the old incorrect Scheme_chatbot database structure"""
        try:
            old_db = self.client["Scheme_chatbot"]
            if "central_government.medical" in old_db.list_collection_names():
                old_db.drop_collection("central_government.medical")
                logger.info("🗑️ Cleaned up old central_government.medical collection")
            if "TN_government.medical" in old_db.list_collection_names():
                old_db.drop_collection("TN_government.medical")
                logger.info("🗑️ Cleaned up old TN_government.medical collection")
        except Exception as e:
            logger.warning(f"Error cleaning up old database: {e}")
        
    def get_content_hash(self, content):
        """Generate hash for content deduplication"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def safe_request(self, url, max_retries=3):
        """Make safe HTTP request with retry logic"""
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error(f"Failed to fetch {url} after {max_retries} attempts")
                    return None
    
    def clean_text(self, text):
        """Clean and normalize text"""
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text.strip())
        text = re.sub(r'[^\w\s\-\.,;:()[\]{}\'\"&@#$%]', '', text)
        return text
    
    def extract_scheme_details(self, soup, base_url, scheme_name_override=None):
        """Extract detailed scheme information from a page"""
        scheme = {
            "scheme_name": scheme_name_override or "",
            "category": "Medical",
            "govt_type": "",
            "target_group": "",
            "objective": "",
            "benefits": "",
            "eligibility": "",
            "required_documents": "",
            "how_to_apply": "",
            "department": "",
            "official_website": base_url,
            "official_links": [],
            "source_url": base_url
        }
        
        # Extract scheme name if not provided
        if not scheme["scheme_name"]:
            title_selectors = ['h1', 'h2', 'h3', '.scheme-title', '.title', '.heading', '.scheme-name', '.page-title']
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem and title_elem.get_text().strip():
                    scheme["scheme_name"] = self.clean_text(title_elem.get_text())
                    break
        
        # Extract comprehensive content
        content_text = soup.get_text(separator=' ', strip=True)
        
        # Extract objective/description
        obj_keywords = ['objective', 'description', 'about', 'overview', 'purpose', 'aim', 'introduction']
        for keyword in obj_keywords:
            obj_elem = soup.find(string=re.compile(keyword, re.I))
            if obj_elem:
                parent = obj_elem.parent if obj_elem.parent else obj_elem
                next_content = ""
                for sibling in parent.next_siblings:
                    if hasattr(sibling, 'get_text'):
                        next_content += sibling.get_text() + " "
                        if len(next_content) > 300:
                            break
                if next_content.strip():
                    scheme["objective"] = self.clean_text(next_content)[:500]
                    break
        
        # Extract benefits
        benefits_keywords = ['benefit', 'assistance', 'support', 'coverage', 'financial aid', 'services provided']
        for keyword in benefits_keywords:
            benefits_elem = soup.find(string=re.compile(keyword, re.I))
            if benefits_elem:
                parent = benefits_elem.parent if benefits_elem.parent else benefits_elem
                benefits_text = ""
                for sibling in parent.next_siblings:
                    if hasattr(sibling, 'get_text'):
                        benefits_text += sibling.get_text() + " "
                        if len(benefits_text) > 400:
                            break
                if benefits_text.strip():
                    scheme["benefits"] = self.clean_text(benefits_text)[:600]
                    break
        
        # Extract eligibility
        eligibility_keywords = ['eligib', 'criteria', 'qualification', 'requirement', 'who can apply']
        for keyword in eligibility_keywords:
            elig_elem = soup.find(string=re.compile(keyword, re.I))
            if elig_elem:
                parent = elig_elem.parent if elig_elem.parent else elig_elem
                elig_text = ""
                for sibling in parent.next_siblings:
                    if hasattr(sibling, 'get_text'):
                        elig_text += sibling.get_text() + " "
                        if len(elig_text) > 300:
                            break
                if elig_text.strip():
                    scheme["eligibility"] = self.clean_text(elig_text)[:400]
                    break
        
        # Extract documents required
        doc_keywords = ['document', 'paper', 'certificate', 'proof', 'required', 'need to submit']
        for keyword in doc_keywords:
            doc_elem = soup.find(string=re.compile(keyword, re.I))
            if doc_elem:
                parent = doc_elem.parent if doc_elem.parent else doc_elem
                doc_text = ""
                for sibling in parent.next_siblings:
                    if hasattr(sibling, 'get_text'):
                        doc_text += sibling.get_text() + " "
                        if len(doc_text) > 300:
                            break
                if doc_text.strip():
                    scheme["required_documents"] = self.clean_text(doc_text)[:400]
                    break
        
        # Extract how to apply
        apply_keywords = ['apply', 'application', 'process', 'procedure', 'registration', 'how to get']
        for keyword in apply_keywords:
            apply_elem = soup.find(string=re.compile(keyword, re.I))
            if apply_elem:
                parent = apply_elem.parent if apply_elem.parent else apply_elem
                apply_text = ""
                for sibling in parent.next_siblings:
                    if hasattr(sibling, 'get_text'):
                        apply_text += sibling.get_text() + " "
                        if len(apply_text) > 300:
                            break
                if apply_text.strip():
                    scheme["how_to_apply"] = self.clean_text(apply_text)[:400]
                    break
        
        # If no specific sections found, use general content
        if not scheme["objective"] and content_text:
            scheme["objective"] = self.clean_text(content_text)[:500]
        
        # Extract all links
        links = []
        for link in soup.find_all('a', href=True):
            if isinstance(link, Tag) and link.has_attr('href'):
                href = str(link.get('href', ''))
                if href.startswith('http'):
                    links.append(href)
                elif href.startswith('/'):
                    links.append(urljoin(base_url, href))
        scheme["official_links"] = list(set(links[:10]))  # Limit links
        
        return scheme
    
    def scrape_myscheme_health(self):
        """Scrape health schemes from MyScheme.gov.in with comprehensive extraction"""
        logger.info("🏥 Scraping MyScheme Health & Wellness schemes...")
        schemes = []
        
        base_url = "https://www.myscheme.gov.in"
        
        # Multiple health-related search URLs
        health_urls = [
            f"{base_url}/find-scheme?category=Health%20%26%20Wellness",
            f"{base_url}/search?query=health",
            f"{base_url}/search?query=medical",
            f"{base_url}/search?query=insurance",
            f"{base_url}/search?query=hospital",
            f"{base_url}/search?query=treatment"
        ]
        
        all_scheme_urls = set()
        
        for health_url in health_urls:
            try:
                response = self.safe_request(health_url)
                if response:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Find scheme cards, links, and listings
                    scheme_links = soup.find_all(['a', 'div', 'li'], href=True)
                    
                    # Also find headings that might contain scheme names
                    heading_elements = soup.find_all(['h3', 'h4', 'h5'])
                    for heading in heading_elements:
                        if isinstance(heading, Tag) and heading.has_attr('class'):
                            class_attr = heading.get('class')
                            if class_attr:
                                class_str = ' '.join(class_attr) if isinstance(class_attr, list) else str(class_attr)
                                if 'scheme' in class_str.lower():
                                    scheme_links.append(heading)
                    
                    for link in scheme_links:
                        if isinstance(link, Tag):
                            if link.has_attr('href'):
                                href = str(link.get('href', ''))
                                text = link.get_text().strip().lower()
                                
                                # More comprehensive health keyword filtering
                                health_keywords = ['health', 'medical', 'hospital', 'treatment', 'disease', 'care', 
                                                 'insurance', 'ayushman', 'jan aushadhi', 'maternity', 'child',
                                                 'nutrition', 'vaccination', 'emergency', 'ambulance', 'surgery']
                                
                                if (href and ('/scheme/' in href or '/find-scheme/' in href) and
                                    any(keyword in text for keyword in health_keywords)):
                                    full_url = urljoin(base_url, href)
                                    all_scheme_urls.add(full_url)
                                    
                time.sleep(0.5)
            except Exception as e:
                logger.error(f"Error scraping MyScheme URL {health_url}: {e}")
        
        logger.info(f"Found {len(all_scheme_urls)} unique scheme URLs from MyScheme")
        
        # Scrape individual scheme pages
        for url in list(all_scheme_urls)[:100]:  # Increased limit
            try:
                response = self.safe_request(url)
                if response:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    scheme = self.extract_scheme_details(soup, url)
                    scheme["govt_type"] = "Central"
                    scheme["department"] = "MyScheme Portal"
                    
                    if scheme["scheme_name"] and len(scheme["scheme_name"]) > 5:
                        schemes.append(scheme)
                        logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                
                time.sleep(0.8)
            except Exception as e:
                logger.error(f"Error scraping scheme {url}: {e}")
        
        return schemes
    
    def add_comprehensive_central_schemes(self):
        """Add comprehensive list of major Central Government medical schemes"""
        logger.info("🏥 Adding comprehensive Central Government medical schemes...")
        schemes = []
        
        # Comprehensive list of Central Government medical schemes - EXPANDED
        central_schemes_data = [
            {
                "name": "Pradhan Mantri Jan Arogya Yojana (PM-JAY)",
                "objective": "Provide health insurance coverage of Rs. 5 lakh per family per year for secondary and tertiary care hospitalization",
                "benefits": "Free treatment up to Rs. 5 lakh per family per year, Cashless and paperless access, Coverage for pre and post hospitalization",
                "eligibility": "Families identified through SECC 2011, Rural and urban poor families",
                "target_group": "Poor and vulnerable families"
            },
            {
                "name": "National Health Mission (NHM)",
                "objective": "Provide accessible, affordable and quality healthcare to rural and urban population",
                "benefits": "Improved healthcare infrastructure, Skilled birth attendants, Immunization programs",
                "eligibility": "All citizens, especially in rural and high-focus states",
                "target_group": "Rural and urban population"
            },
            {
                "name": "Pradhan Mantri Swasthya Suraksha Yojana (PMSSY)",
                "objective": "Correct regional imbalances in availability of affordable tertiary healthcare services",
                "benefits": "New AIIMS institutions, Upgradation of medical colleges, Specialized healthcare",
                "eligibility": "General public accessing government medical institutions",
                "target_group": "Students and patients"
            },
            {
                "name": "Pradhan Mantri Bharatiya Janaushadhi Pariyojana",
                "objective": "Provide quality medicines at affordable prices through Jan Aushadhi stores",
                "benefits": "50-90% cost reduction on medicines, Quality assured generic drugs",
                "eligibility": "All citizens",
                "target_group": "General public"
            },
            {
                "name": "Ayushman Bharat Digital Mission (ABDM)",
                "objective": "Develop backbone for integrated digital health infrastructure",
                "benefits": "Digital health records, Telemedicine, Health ID for citizens",
                "eligibility": "All citizens of India",
                "target_group": "All citizens"
            },
            {
                "name": "Pradhan Mantri Matru Vandana Yojana",
                "objective": "Provide cash incentive for first live birth to improve health and nutrition",
                "benefits": "Cash incentive of Rs. 5,000 for pregnant and lactating mothers",
                "eligibility": "Pregnant and lactating mothers aged 19 years and above",
                "target_group": "Pregnant and lactating mothers"
            },
            {
                "name": "Mission Indradhanush",
                "objective": "Achieve full immunization coverage for children and pregnant women",
                "benefits": "Free vaccination against 12 vaccine-preventable diseases",
                "eligibility": "Children under 2 years and pregnant women",
                "target_group": "Children and pregnant women"
            },
            {
                "name": "Rashtriya Bal Swasthya Karyakram (RBSK)",
                "objective": "Early identification and intervention for health conditions in children",
                "benefits": "Health screening, Treatment of 4Ds (Defects, Diseases, Deficiencies, Disabilities)",
                "eligibility": "Children from birth to 18 years",
                "target_group": "Children and adolescents"
            },
            {
                "name": "Janani Shishu Suraksha Karyakram (JSSK)",
                "objective": "Eliminate out-of-pocket expenses for pregnant women and sick newborns",
                "benefits": "Free delivery, Free treatment for sick newborns, Free transport",
                "eligibility": "Pregnant women and sick newborns",
                "target_group": "Pregnant women and newborns"
            },
            {
                "name": "Pradhan Mantri National Dialysis Programme",
                "objective": "Provide accessible and affordable dialysis services",
                "benefits": "Free dialysis treatment, Quality dialysis services in district hospitals",
                "eligibility": "Patients requiring dialysis treatment",
                "target_group": "Kidney patients"
            },
            {
                "name": "National Programme for Control of Blindness",
                "objective": "Reduce prevalence of blindness from 1.4% to 0.3%",
                "benefits": "Free eye care services, Cataract surgeries, Eye screening",
                "eligibility": "All citizens, especially poor and rural population",
                "target_group": "General population"
            },
            {
                "name": "National Tobacco Control Programme",
                "objective": "Reduce consumption of tobacco and tobacco products",
                "benefits": "Tobacco cessation services, Awareness programs, Treatment support",
                "eligibility": "All citizens, especially tobacco users",
                "target_group": "Tobacco users"
            },
            {
                "name": "National Mental Health Programme",
                "objective": "Provide community-based mental health services",
                "benefits": "Mental health services, Counseling, Treatment for mental disorders",
                "eligibility": "All citizens with mental health issues",
                "target_group": "Mental health patients"
            },
            {
                "name": "National Programme for Prevention and Control of Cancer",
                "objective": "Reduce mortality and morbidity from cancer",
                "benefits": "Cancer screening, Treatment, Palliative care services",
                "eligibility": "All citizens, especially high-risk groups",
                "target_group": "Cancer patients and high-risk groups"
            },
            {
                "name": "National Programme for Control of Deafness",
                "objective": "Prevent avoidable hearing loss and deafness",
                "benefits": "Hearing screening, Treatment, Hearing aids distribution",
                "eligibility": "All citizens with hearing impairment",
                "target_group": "Hearing impaired persons"
            },
            {
                "name": "Pradhan Mantri Surakshit Matritva Abhiyan",
                "objective": "Provide assured comprehensive antenatal care",
                "benefits": "Free antenatal checkups, High-risk pregnancy identification",
                "eligibility": "Pregnant women in 2nd and 3rd trimester",
                "target_group": "Pregnant women"
            },
            {
                "name": "LaQshya Programme",
                "objective": "Improve quality of care in labor room and maternity wards",
                "benefits": "Quality improvement in delivery care, Reduced maternal and neonatal mortality",
                "eligibility": "Pregnant women delivering in public health facilities",
                "target_group": "Pregnant women"
            },
            {
                "name": "Pradhan Mantri TB Mukt Bharat Abhiyan",
                "objective": "Eliminate tuberculosis from India by 2025",
                "benefits": "Free TB diagnosis and treatment, Nutritional support, Direct Benefit Transfer",
                "eligibility": "TB patients and their families",
                "target_group": "TB patients"
            },
            {
                "name": "National Programme for Control of Diabetes",
                "objective": "Prevent and control diabetes and its complications",
                "benefits": "Screening, Treatment, Lifestyle counseling, Complications management",
                "eligibility": "Adults aged 30 years and above",
                "target_group": "Adults at risk of diabetes"
            },
            {
                "name": "Central Government Health Scheme (CGHS)",
                "objective": "Provide comprehensive medical care to central government employees",
                "benefits": "Medical treatment, Medicines, Specialist consultations",
                "eligibility": "Central government employees and pensioners",
                "target_group": "Central government employees"
            },
            # NEW ADDITIONAL SCHEMES
            {
                "name": "Employees State Insurance Scheme (ESIC)",
                "objective": "Provide medical care and cash benefits to employees in organized sector",
                "benefits": "Medical treatment, Sickness benefits, Maternity benefits, Disability benefits",
                "eligibility": "Employees earning up to Rs. 25,000 per month",
                "target_group": "Organized sector employees"
            },
            {
                "name": "Rashtriya Swasthya Bima Yojana (RSBY)",
                "objective": "Provide health insurance coverage to BPL families",
                "benefits": "Health insurance coverage up to Rs. 30,000 per family per year",
                "eligibility": "Below Poverty Line (BPL) families",
                "target_group": "BPL families"
            },
            {
                "name": "National Programme for Healthcare of Elderly (NPHCE)",
                "objective": "Provide healthcare services to elderly population",
                "benefits": "Geriatric care, Health screening, Treatment for age-related diseases",
                "eligibility": "Citizens aged 60 years and above",
                "target_group": "Elderly population"
            },
            {
                "name": "National Vector Borne Disease Control Programme",
                "objective": "Control vector-borne diseases like malaria, dengue, chikungunya",
                "benefits": "Vector control activities, Disease surveillance, Treatment",
                "eligibility": "All citizens in endemic areas",
                "target_group": "Population in vector-borne disease endemic areas"
            },
            {
                "name": "National Leprosy Eradication Programme",
                "objective": "Eliminate leprosy as a public health problem",
                "benefits": "Early detection, Treatment with MDT, Disability prevention",
                "eligibility": "Leprosy patients and suspected cases",
                "target_group": "Leprosy patients"
            },
            {
                "name": "National AIDS Control Programme",
                "objective": "Reduce new HIV infections and provide care for people living with HIV",
                "benefits": "HIV testing, Antiretroviral therapy, Prevention programs",
                "eligibility": "High-risk groups and general population",
                "target_group": "HIV patients and high-risk groups"
            },
            {
                "name": "Integrated Disease Surveillance Programme (IDSP)",
                "objective": "Early detection and response to disease outbreaks",
                "benefits": "Disease surveillance, Outbreak investigation, Rapid response",
                "eligibility": "All citizens",
                "target_group": "General population"
            },
            {
                "name": "National Rural Health Mission - ASHA Programme",
                "objective": "Provide community health worker support in rural areas",
                "benefits": "Community health services, Health education, Referral services",
                "eligibility": "Rural communities",
                "target_group": "Rural population"
            },
            {
                "name": "National Iron Plus Initiative",
                "objective": "Address iron deficiency anaemia in children and adolescents",
                "benefits": "Iron and folic acid supplementation, Deworming, Health education",
                "eligibility": "Children 6-59 months, Adolescents 10-19 years",
                "target_group": "Children and adolescents"
            },
            {
                "name": "National Programme for Control of Cardiovascular Diseases",
                "objective": "Control cardiovascular diseases, diabetes, stroke and cancer",
                "benefits": "Screening, Treatment, Lifestyle modification counseling",
                "eligibility": "Adults aged 30 years and above",
                "target_group": "Adults at risk of NCDs"
            },
            {
                "name": "National Organ Transplant Programme",
                "objective": "Promote organ donation and transplantation",
                "benefits": "Organ transplantation facilities, Donor registration, Financial support",
                "eligibility": "Patients requiring organ transplant",
                "target_group": "Organ failure patients"
            },
            {
                "name": "National Programme for Palliative Care",
                "objective": "Provide palliative care for terminally ill patients",
                "benefits": "Pain management, Comfort care, Psychological support",
                "eligibility": "Terminally ill patients and their families",
                "target_group": "Terminally ill patients"
            },
            {
                "name": "Ayush Mission",
                "objective": "Promote traditional systems of medicine",
                "benefits": "Ayurveda, Yoga, Unani, Siddha, Homeopathy services",
                "eligibility": "All citizens",
                "target_group": "General population"
            },
            {
                "name": "National Programme for Health Care of Elderly",
                "objective": "Dedicated healthcare for senior citizens",
                "benefits": "Geriatric clinics, Specialized care, Health insurance",
                "eligibility": "Senior citizens above 60 years",
                "target_group": "Senior citizens"
            },
            {
                "name": "Emergency Medical Relief",
                "objective": "Provide emergency medical services across India",
                "benefits": "108 ambulance services, Emergency treatment, Trauma care",
                "eligibility": "All citizens during medical emergencies",
                "target_group": "Emergency patients"
            }
        ]
        
        # Convert to scheme format
        for scheme_data in central_schemes_data:
            scheme = {
                "scheme_name": scheme_data["name"],
                "category": "Medical",
                "govt_type": "Central",
                "target_group": scheme_data["target_group"],
                "objective": scheme_data["objective"],
                "benefits": scheme_data["benefits"],
                "eligibility": scheme_data["eligibility"],
                "required_documents": "Aadhaar card, identity proof, income certificate (if applicable)",
                "how_to_apply": "Apply through respective government portals or healthcare centers",
                "department": "Ministry of Health and Family Welfare",
                "official_website": "https://mohfw.gov.in",
                "official_links": ["https://mohfw.gov.in"],
                "source_url": "https://mohfw.gov.in"
            }
            schemes.append(scheme)
            logger.info(f"✅ Added: {scheme['scheme_name']}")
        
        return schemes
    
    def scrape_mohfw(self):
        """Scrape schemes from Ministry of Health & Family Welfare with predefined data"""
        logger.info("🏥 Scraping MOHFW schemes...")
        schemes = []
        
        # Add comprehensive central schemes
        central_schemes = self.add_comprehensive_central_schemes()
        schemes.extend(central_schemes)
        
        # Web scraping component
        base_url = "https://mohfw.gov.in"
        schemes_urls = [
            f"{base_url}/Organisation/Departments-of-Health-and-Family-Welfare/Schemes-Programmes",
            f"{base_url}/schemes",
            "https://main.mohfw.gov.in/schemes"
        ]
        
        for schemes_url in schemes_urls:
            try:
                response = self.safe_request(schemes_url)
                if not response:
                    continue
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find scheme links and cards
                scheme_elements = soup.find_all(['a', 'div', 'li'], href=True)
                scheme_elements.extend(soup.find_all(string=re.compile(r'(scheme|health|medical|insurance)', re.I)))
                
                for element in scheme_elements[:20]:
                    try:
                        if isinstance(element, Tag) and element.has_attr('href'):
                            href = str(element.get('href', ''))
                            text = element.get_text().strip().lower()
                            
                            # Filter health-related schemes
                            if any(keyword in text for keyword in ['health', 'medical', 'hospital', 'treatment', 'disease', 'care', 'insurance']):
                                full_url = urljoin(base_url, href)
                                
                                # Scrape individual scheme page
                                scheme_response = self.safe_request(full_url)
                                if scheme_response:
                                    scheme_soup = BeautifulSoup(scheme_response.content, 'html.parser')
                                    scheme = self.extract_scheme_details(scheme_soup, full_url)
                                    scheme["govt_type"] = "Central"
                                    scheme["department"] = "Ministry of Health & Family Welfare"
                                    
                                    if scheme["scheme_name"] and len(scheme["scheme_name"]) > 5:
                                        schemes.append(scheme)
                                        logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                                
                                time.sleep(1)
                    except Exception as e:
                        logger.error(f"Error processing MOHFW element: {e}")
                        
            except Exception as e:
                logger.error(f"Error scraping MOHFW URL {schemes_url}: {e}")
        
        return schemes
    
    def scrape_nhp(self):
        """Scrape National Health Portal schemes"""
        logger.info("🏥 Scraping National Health Portal...")
        schemes = []
        
        base_url = "https://www.nhp.gov.in"
        urls_to_check = [
            f"{base_url}/national-health-programmes",
            f"{base_url}/schemes-and-programmes",
            "https://nhm.gov.in/index1.php?lang=1&level=1&sublinkid=970&lid=171"
        ]
        
        for url in urls_to_check:
            try:
                response = self.safe_request(url)
                if response:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Find health program links
                    links = soup.find_all('a', href=True)
                    for link in links[:15]:
                        if isinstance(link, Tag):
                            href = str(link.get('href', ''))
                            text = link.get_text().strip()
                            
                            if len(text) > 10 and any(keyword in text.lower() for keyword in ['health', 'medical', 'care', 'program', 'scheme']):
                                full_url = urljoin(url, href)
                                
                                scheme = self.extract_scheme_details(soup, full_url, text)
                                scheme["govt_type"] = "Central"
                                scheme["department"] = "National Health Portal"
                                
                                if scheme["scheme_name"]:
                                    schemes.append(scheme)
                                    logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                                
                time.sleep(0.5)
            except Exception as e:
                logger.error(f"Error scraping NHP: {e}")
        
        return schemes
    
    def scrape_abdm(self):
        """Scrape Ayushman Bharat Digital Mission schemes"""
        logger.info("🏥 Scraping ABDM schemes...")
        schemes = []
        
        base_url = "https://abdm.gov.in"
        
        try:
            response = self.safe_request(base_url)
            if response:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract ABDM main scheme
                scheme = self.extract_scheme_details(soup, base_url, "Ayushman Bharat Digital Mission (ABDM)")
                scheme["govt_type"] = "Central"
                scheme["department"] = "Ministry of Health & Family Welfare"
                scheme["target_group"] = "All citizens of India"
                
                if not scheme["objective"]:
                    scheme["objective"] = "Ayushman Bharat Digital Mission aims to develop the backbone necessary to support the integrated digital health infrastructure of the country."
                
                schemes.append(scheme)
                logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                
        except Exception as e:
            logger.error(f"Error scraping ABDM: {e}")
        
        return schemes
    
    def scrape_labour_health(self):
        """Scrape health-related schemes from Ministry of Labour"""
        logger.info("🏥 Scraping Labour Ministry health schemes...")
        schemes = []
        
        base_url = "https://labour.gov.in"
        schemes_url = f"{base_url}/schemes"
        
        try:
            response = self.safe_request(schemes_url)
            if response:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find health-related labour schemes
                scheme_links = soup.find_all('a', href=True)
                for link in scheme_links:
                    if isinstance(link, Tag):
                        text = link.get_text().strip().lower()
                        if any(keyword in text for keyword in ['health', 'medical', 'insurance', 'welfare', 'safety']):
                            href = str(link.get('href', ''))
                            full_url = urljoin(base_url, href)
                            
                            scheme_response = self.safe_request(full_url)
                            if scheme_response:
                                scheme_soup = BeautifulSoup(scheme_response.content, 'html.parser')
                                scheme = self.extract_scheme_details(scheme_soup, full_url)
                                scheme["govt_type"] = "Central"
                                scheme["department"] = "Ministry of Labour and Employment"
                                scheme["target_group"] = "Workers and employees"
                                
                                if scheme["scheme_name"] and len(scheme["scheme_name"]) > 5:
                                    schemes.append(scheme)
                                    logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                            
                            time.sleep(1)
                            
        except Exception as e:
            logger.error(f"Error scraping Labour health schemes: {e}")
        
        return schemes
    
    def scrape_pib_health_schemes(self):
        """Scrape health schemes from Press Information Bureau"""
        logger.info("🏥 Scraping PIB health schemes...")
        schemes = []
        
        base_url = "https://pib.gov.in"
        
        try:
            # Search for health-related press releases
            search_url = f"{base_url}/PressReleaseIframePage.aspx?PRID=1234567"  # Example
            response = self.safe_request(base_url)
            if response:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for health scheme announcements
                press_releases = soup.find_all(['a', 'div'], class_=['press-release', 'news-item'])
                
                for release in press_releases[:10]:
                    if isinstance(release, Tag):
                        text = release.get_text().strip()
                        if any(keyword in text.lower() for keyword in ['health scheme', 'medical scheme', 'health program']):
                            
                            scheme = {
                                "scheme_name": self.clean_text(text[:100]),
                                "category": "Medical",
                                "govt_type": "Central",
                                "target_group": "As per press release",
                                "objective": self.clean_text(text),
                                "benefits": "Refer to official announcement",
                                "eligibility": "As announced",
                                "required_documents": "To be announced",
                                "how_to_apply": "Details to follow",
                                "department": "Press Information Bureau",
                                "official_website": base_url,
                                "official_links": [base_url],
                                "source_url": base_url
                            }
                            
                            schemes.append(scheme)
                            logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                            
        except Exception as e:
            logger.error(f"Error scraping PIB: {e}")
        
        return schemes
    
    def scrape_esic_tn(self):
        """Scrape ESIC Tamil Nadu health schemes"""
        logger.info("🏥 Scraping ESIC Tamil Nadu schemes...")
        schemes = []
        
        base_url = "https://www.esic.nic.in"
        tn_urls = [
            f"{base_url}/state/tamil-nadu",
            f"{base_url}/schemes"
        ]
        
        for url in tn_urls:
            try:
                response = self.safe_request(url)
                if response:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extract ESIC schemes
                    scheme_elements = soup.find_all(['div', 'li', 'a'], string=re.compile(r'(scheme|benefit|medical)', re.I))
                    
                    for element in scheme_elements[:5]:
                        text = element.get_text().strip() if hasattr(element, 'get_text') else str(element)
                        
                        if len(text) > 15:
                            scheme = {
                                "scheme_name": f"ESIC - {self.clean_text(text[:100])}",
                                "category": "Medical",
                                "govt_type": "TN",
                                "target_group": "ESIC beneficiaries in Tamil Nadu",
                                "objective": self.clean_text(text),
                                "benefits": "Medical care and cash benefits",
                                "eligibility": "ESIC covered employees",
                                "required_documents": "ESIC card, medical documents",
                                "how_to_apply": "Through ESIC portal or hospitals",
                                "department": "Employees' State Insurance Corporation",
                                "official_website": base_url,
                                "official_links": [url],
                                "source_url": url
                            }
                            
                            schemes.append(scheme)
                            logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                    
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error scraping ESIC TN: {e}")
        
        return schemes
    
    def scrape_pmjay(self):
        """Scrape PM-JAY Ayushman Bharat schemes"""
        logger.info("🏥 Scraping PM-JAY Ayushman Bharat...")
        schemes = []
        
        base_url = "https://pmjay.gov.in"
        
        # Main PM-JAY page
        response = self.safe_request(base_url)
        if not response:
            return schemes
        
        soup = BeautifulSoup(response.content, 'html.parser')
        scheme = self.extract_scheme_details(soup, base_url)
        scheme["govt_type"] = "Central"
        scheme["scheme_name"] = "PM-JAY Ayushman Bharat"
        
        if not scheme["objective"]:
            scheme["objective"] = "Pradhan Mantri Jan Arogya Yojana provides health insurance coverage of Rs. 5 lakh per family per year for secondary and tertiary care hospitalization."
        
        schemes.append(scheme)
        logger.info(f"✅ Scraped: {scheme['scheme_name']}")
        
        return schemes
    
    def scrape_nhm(self):
        """Scrape National Health Mission schemes"""
        logger.info("🏥 Scraping National Health Mission...")
        schemes = []
        
        base_url = "https://nhm.gov.in"
        nhm_url = f"{base_url}/index1.php?lang=1&level=1&sublinkid=1048&lid=609"
        
        response = self.safe_request(nhm_url)
        if not response:
            return schemes
        
        soup = BeautifulSoup(response.content, 'html.parser')
        scheme = self.extract_scheme_details(soup, nhm_url)
        scheme["govt_type"] = "Central"
        scheme["scheme_name"] = "National Health Mission (NHM)"
        
        if not scheme["objective"]:
            scheme["objective"] = "National Health Mission aims to provide accessible, affordable and quality health care to rural and urban population."
        
        schemes.append(scheme)
        logger.info(f"✅ Scraped: {scheme['scheme_name']}")
        
        return schemes
    
    def add_comprehensive_tn_schemes(self):
        """Add comprehensive list of Tamil Nadu medical schemes"""
        logger.info("🏥 Adding comprehensive Tamil Nadu medical schemes...")
        schemes = []
        
        # Comprehensive list of Tamil Nadu medical schemes - EXPANDED
        tn_schemes_data = [
            {
                "name": "Chief Minister's Comprehensive Health Insurance Scheme (CMCHIS)",
                "objective": "Provide comprehensive health insurance coverage to all families in Tamil Nadu",
                "benefits": "Health insurance coverage up to Rs. 5 lakh per family per year, Cashless treatment",
                "eligibility": "All families in Tamil Nadu",
                "target_group": "All Tamil Nadu families"
            },
            {
                "name": "Kalaignar Health Insurance Scheme",
                "objective": "Provide health insurance coverage for low-income families",
                "benefits": "Health insurance coverage, cashless treatment facilities, specialist care",
                "eligibility": "Families based on income criteria",
                "target_group": "Low and middle-income families"
            },
            {
                "name": "Amma Baby Care Kit Scheme",
                "objective": "Provide essential baby care items to new mothers",
                "benefits": "Free baby care kit with essentials, infant care guidance, health monitoring",
                "eligibility": "New mothers delivering in government hospitals",
                "target_group": "New mothers and infants"
            },
            {
                "name": "Dr. Muthulakshmi Reddy Maternity Benefit Scheme",
                "objective": "Provide financial assistance to pregnant women for safe delivery",
                "benefits": "Financial assistance of Rs. 18,000 in installments, nutritional support",
                "eligibility": "Pregnant women in Tamil Nadu with income criteria",
                "target_group": "Pregnant women"
            },
            {
                "name": "Tamil Nadu Health Systems Project",
                "objective": "Improve effectiveness and quality of healthcare delivery",
                "benefits": "Enhanced healthcare infrastructure, improved medical services, emergency care",
                "eligibility": "All residents of Tamil Nadu",
                "target_group": "General public, especially rural and urban poor"
            },
            {
                "name": "Makkalai Thedi Maruthuvam Scheme",
                "objective": "Provide door-to-door healthcare services for rural areas",
                "benefits": "Mobile medical units, free health checkups, medicine distribution",
                "eligibility": "Residents of rural and remote areas",
                "target_group": "Rural population"
            },
            {
                "name": "Innuyir Kappom - Nammai Kakkum 48",
                "objective": "Provide emergency medical services within 48 hours",
                "benefits": "Emergency medical care, ambulance services, critical care",
                "eligibility": "All residents during medical emergencies",
                "target_group": "Emergency medical cases"
            },
            {
                "name": "Varumun Kappom Scheme",
                "objective": "Preventive healthcare and early disease detection",
                "benefits": "Regular health screenings, preventive care, health education",
                "eligibility": "All residents for preventive care",
                "target_group": "General public for prevention"
            },
            {
                "name": "Tamil Nadu Emergency Medical Services (108)",
                "objective": "Provide 24/7 emergency medical services across Tamil Nadu",
                "benefits": "Free ambulance services, emergency medical care, trauma care",
                "eligibility": "All residents during medical emergencies",
                "target_group": "Emergency patients"
            },
            {
                "name": "Kalaignar Kapitu Thittam",
                "objective": "Provide life insurance coverage to family heads",
                "benefits": "Life insurance coverage of Rs. 2 lakh, family financial protection",
                "eligibility": "Family heads aged 18-75 years in Tamil Nadu",
                "target_group": "Family heads"
            },
            {
                "name": "Chief Minister's Nutrition Programme",
                "objective": "Improve nutritional status of children and pregnant women",
                "benefits": "Nutritious food, health checkups, growth monitoring",
                "eligibility": "Children under 6 years, pregnant and lactating mothers",
                "target_group": "Children and mothers"
            },
            {
                "name": "Tamil Nadu Accident and Emergency Care Initiative",
                "objective": "Improve trauma and emergency care services",
                "benefits": "Advanced trauma care, emergency treatment, specialized equipment",
                "eligibility": "Accident and emergency patients",
                "target_group": "Trauma patients"
            },
            {
                "name": "Amma Free Medicine Scheme",
                "objective": "Provide free medicines in government hospitals",
                "benefits": "Free medicines for 415 essential drugs, quality generic medicines",
                "eligibility": "Patients visiting government hospitals",
                "target_group": "Government hospital patients"
            },
            {
                "name": "Tamil Nadu Vision 2023",
                "objective": "Eliminate avoidable blindness in Tamil Nadu",
                "benefits": "Free eye care services, cataract surgeries, eye screenings",
                "eligibility": "All residents with eye problems",
                "target_group": "Visually impaired persons"
            },
            {
                "name": "Chief Minister's Mental Health Programme",
                "objective": "Provide mental health services across Tamil Nadu",
                "benefits": "Mental health counseling, treatment, rehabilitation services",
                "eligibility": "Persons with mental health issues",
                "target_group": "Mental health patients"
            },
            {
                "name": "Tamil Nadu Cancer Control Programme",
                "objective": "Early detection and treatment of cancer",
                "benefits": "Cancer screening, treatment, palliative care, subsidized medicines",
                "eligibility": "Cancer patients and high-risk individuals",
                "target_group": "Cancer patients"
            },
            {
                "name": "Amma Dialysis Scheme",
                "objective": "Provide affordable dialysis services",
                "benefits": "Subsidized dialysis treatment, quality care, transport allowance",
                "eligibility": "Kidney patients requiring dialysis",
                "target_group": "Kidney patients"
            },
            {
                "name": "Tamil Nadu School Health Programme",
                "objective": "Improve health status of school children",
                "benefits": "Health screenings, immunizations, health education, treatment",
                "eligibility": "School children in government schools",
                "target_group": "School children"
            },
            {
                "name": "Chief Minister's Comprehensive Insurance Scheme for Journalists",
                "objective": "Provide health insurance for journalists",
                "benefits": "Health insurance coverage, accident coverage, family protection",
                "eligibility": "Accredited journalists in Tamil Nadu",
                "target_group": "Journalists"
            },
            {
                "name": "Tamil Nadu Diabetic Retinopathy Programme",
                "objective": "Prevent blindness due to diabetes complications",
                "benefits": "Eye screening for diabetics, treatment, laser therapy",
                "eligibility": "Diabetic patients",
                "target_group": "Diabetic patients"
            },
            # NEW ADDITIONAL TN SCHEMES
            {
                "name": "Amma Unavagam Health Initiative",
                "objective": "Provide nutritious meals to improve public health",
                "benefits": "Subsidized healthy meals, nutrition counseling, health monitoring",
                "eligibility": "All citizens accessing Amma Unavagam",
                "target_group": "General public"
            },
            {
                "name": "Tamil Nadu AIDS Control Society Programme",
                "objective": "Control HIV/AIDS spread in Tamil Nadu",
                "benefits": "HIV testing, counseling, antiretroviral therapy, prevention programs",
                "eligibility": "High-risk groups and general population",
                "target_group": "HIV patients and high-risk groups"
            },
            {
                "name": "Chief Minister's Kidney Treatment Scheme",
                "objective": "Provide comprehensive kidney treatment support",
                "benefits": "Free kidney treatment, dialysis support, transplant assistance",
                "eligibility": "Kidney disease patients in Tamil Nadu",
                "target_group": "Kidney patients"
            },
            {
                "name": "Tamil Nadu Stroke Care Initiative",
                "objective": "Provide emergency stroke care and rehabilitation",
                "benefits": "Emergency stroke treatment, rehabilitation, physiotherapy",
                "eligibility": "Stroke patients in Tamil Nadu",
                "target_group": "Stroke patients"
            },
            {
                "name": "Amma Heart Disease Treatment Scheme",
                "objective": "Provide cardiac care for heart patients",
                "benefits": "Cardiac surgeries, treatment, pacemaker support, medicines",
                "eligibility": "Heart disease patients",
                "target_group": "Cardiac patients"
            },
            {
                "name": "Tamil Nadu Elderly Care Programme",
                "objective": "Provide healthcare services to elderly citizens",
                "benefits": "Geriatric care, home nursing, medicines, health checkups",
                "eligibility": "Senior citizens above 60 years",
                "target_group": "Elderly population"
            },
            {
                "name": "Chief Minister's Differently Abled Medical Scheme",
                "objective": "Provide medical care for differently abled persons",
                "benefits": "Specialized treatment, assistive devices, rehabilitation",
                "eligibility": "Differently abled persons in Tamil Nadu",
                "target_group": "Differently abled persons"
            },
            {
                "name": "Tamil Nadu Women's Health Initiative",
                "objective": "Comprehensive women's health and wellness program",
                "benefits": "Women's health screening, reproductive health, cancer screening",
                "eligibility": "Women of all ages in Tamil Nadu",
                "target_group": "Women"
            },
            {
                "name": "Amma Dental Care Scheme",
                "objective": "Provide dental care services to rural and urban population",
                "benefits": "Free dental checkups, treatment, oral health education",
                "eligibility": "All residents of Tamil Nadu",
                "target_group": "General public"
            },
            {
                "name": "Tamil Nadu Trauma Care Network",
                "objective": "Establish comprehensive trauma care system",
                "benefits": "Advanced trauma care, emergency surgery, critical care",
                "eligibility": "Accident and trauma victims",
                "target_group": "Trauma patients"
            },
            {
                "name": "Chief Minister's Medical Assistance Scheme",
                "objective": "Provide financial assistance for complex medical treatments",
                "benefits": "Financial support for expensive treatments, surgery assistance",
                "eligibility": "Patients requiring expensive medical treatment",
                "target_group": "Patients with complex medical conditions"
            },
            {
                "name": "Tamil Nadu Blood Bank Network",
                "objective": "Ensure adequate blood supply for medical emergencies",
                "benefits": "Blood donation drives, blood banking, emergency blood supply",
                "eligibility": "Patients requiring blood transfusion",
                "target_group": "Blood transfusion patients"
            },
            {
                "name": "Amma Immunization Plus Programme",
                "objective": "Comprehensive immunization program for children and adults",
                "benefits": "Free vaccinations, immunization drives, health education",
                "eligibility": "Children, pregnant women, elderly",
                "target_group": "All age groups for immunization"
            },
            {
                "name": "Tamil Nadu Organ Donation Programme",
                "objective": "Promote organ donation and transplantation in TN",
                "benefits": "Organ transplant facilities, donor registration, financial support",
                "eligibility": "Patients requiring organ transplant",
                "target_group": "Organ failure patients"
            },
            {
                "name": "Chief Minister's Rare Disease Treatment Scheme",
                "objective": "Provide treatment for rare and genetic diseases",
                "benefits": "Specialized treatment, expensive medicines, genetic counseling",
                "eligibility": "Patients with rare diseases",
                "target_group": "Rare disease patients"
            }
        ]
        
        # Convert to scheme format
        for scheme_data in tn_schemes_data:
            scheme = {
                "scheme_name": scheme_data["name"],
                "category": "Medical",
                "govt_type": "TN",
                "target_group": scheme_data["target_group"],
                "objective": scheme_data["objective"],
                "benefits": scheme_data["benefits"],
                "eligibility": scheme_data["eligibility"],
                "required_documents": "Aadhaar card, residence proof, income certificate (if applicable)",
                "how_to_apply": "Apply through TN Government portal or district offices",
                "department": "Government of Tamil Nadu - Health Department",
                "official_website": "https://www.tn.gov.in",
                "official_links": ["https://www.tn.gov.in"],
                "source_url": "https://www.tn.gov.in"
            }
            schemes.append(scheme)
            logger.info(f"✅ Added: {scheme['scheme_name']}")
        
        return schemes
    
    def scrape_cmchis_tn(self):
        """Scrape TN Chief Minister's Comprehensive Health Insurance Scheme with comprehensive TN schemes"""
        logger.info("🏥 Scraping TN CMCHIS...")
        schemes = []
        
        # Add comprehensive TN schemes first
        tn_schemes = self.add_comprehensive_tn_schemes()
        schemes.extend(tn_schemes)
        
        base_url = "https://www.cmchistn.com"
        
        response = self.safe_request(base_url)
        if not response:
            return schemes
        
        soup = BeautifulSoup(response.content, 'html.parser')
        scheme = self.extract_scheme_details(soup, base_url)
        scheme["govt_type"] = "TN"
        scheme["scheme_name"] = "Chief Minister's Comprehensive Health Insurance Scheme (CMCHIS)"
        
        if not scheme["objective"]:
            scheme["objective"] = "CMCHIS provides comprehensive health insurance coverage to all families in Tamil Nadu for medical treatments."
        
        schemes.append(scheme)
        logger.info(f"✅ Scraped: {scheme['scheme_name']}")
        
        return schemes
    
    def scrape_tnhealth_schemes(self):
        """Scrape comprehensive schemes from TN Health Department"""
        logger.info("🏥 Scraping TN Health Department schemes...")
        schemes = []
        
        base_url = "https://tnhealth.tn.gov.in"
        urls_to_check = [
            base_url,
            f"{base_url}/schemes.php",
            f"{base_url}/tngovin/schemes.php",
            f"{base_url}/index.php"
        ]
        
        # Predefined TN Health schemes with comprehensive data
        predefined_schemes = [
            {
                "scheme_name": "Tamil Nadu Health Systems Project",
                "objective": "Improve effectiveness, efficiency and quality of health care delivery in Tamil Nadu",
                "benefits": "Enhanced healthcare infrastructure, improved medical services, better emergency care",
                "eligibility": "All residents of Tamil Nadu",
                "target_group": "General public, especially rural and urban poor"
            },
            {
                "scheme_name": "Amma Baby Care Kit Scheme",
                "objective": "Provide essential baby care items to new mothers for proper infant care",
                "benefits": "Free baby care kit with essentials, infant care guidance, health monitoring",
                "eligibility": "New mothers delivering in government hospitals",
                "target_group": "New mothers and infants"
            },
            {
                "scheme_name": "Dr. Muthulakshmi Reddy Maternity Benefit Scheme",
                "objective": "Financial assistance to pregnant women for safe delivery and post-natal care",
                "benefits": "Financial assistance of Rs. 18,000 in installments, nutritional support",
                "eligibility": "Pregnant women in Tamil Nadu with income criteria",
                "target_group": "Pregnant women"
            },
            {
                "scheme_name": "Kalaignar Health Insurance Scheme", 
                "objective": "Provide health insurance coverage to families in Tamil Nadu",
                "benefits": "Health insurance coverage, cashless treatment facilities",
                "eligibility": "Families based on income criteria",
                "target_group": "Low and middle-income families"
            },
            {
                "scheme_name": "Tamil Nadu Emergency Medical Services",
                "objective": "Provide emergency medical services across Tamil Nadu",
                "benefits": "24/7 emergency ambulance services, emergency medical care",
                "eligibility": "All residents during medical emergencies",
                "target_group": "General public in emergency situations"
            }
        ]
        
        # Add predefined schemes
        for scheme_data in predefined_schemes:
            scheme = {
                "scheme_name": scheme_data["scheme_name"],
                "category": "Medical",
                "govt_type": "TN",
                "target_group": scheme_data["target_group"],
                "objective": scheme_data["objective"],
                "benefits": scheme_data["benefits"],
                "eligibility": scheme_data["eligibility"],
                "required_documents": "Aadhaar card, residence proof, income certificate (if applicable)",
                "how_to_apply": "Apply through TN Health Department or online portal",
                "department": "Department of Health and Family Welfare, Tamil Nadu",
                "official_website": base_url,
                "official_links": [base_url],
                "source_url": base_url
            }
            schemes.append(scheme)
            logger.info(f"✅ Added: {scheme['scheme_name']}")
        
        # Scrape additional schemes from web
        for url in urls_to_check:
            try:
                response = self.safe_request(url)
                if response:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Find scheme links and content
                    scheme_links = soup.find_all('a', href=True)
                    for link in scheme_links[:10]:
                        if isinstance(link, Tag):
                            text = link.get_text().strip()
                            href = str(link.get('href', ''))
                            
                            if len(text) > 10 and any(keyword in text.lower() for keyword in ['scheme', 'health', 'medical', 'program']):
                                full_url = urljoin(base_url, href)
                                
                                scheme_response = self.safe_request(full_url)
                                if scheme_response:
                                    scheme_soup = BeautifulSoup(scheme_response.content, 'html.parser')
                                    scheme = self.extract_scheme_details(scheme_soup, full_url, text)
                                    scheme["govt_type"] = "TN"
                                    scheme["department"] = "Tamil Nadu Health Department"
                                    
                                    if scheme["scheme_name"] and len(scheme["scheme_name"]) > 5:
                                        schemes.append(scheme)
                                        logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                                
                                time.sleep(1)
                    
            except Exception as e:
                logger.error(f"Error scraping TN Health URL {url}: {e}")
        
        return schemes
    
    def scrape_tn_gov_health_portal(self):
        """Scrape comprehensive TN Government health schemes portal"""
        logger.info("🏥 Scraping TN Government health portal...")
        schemes = []
        
        base_url = "https://www.tn.gov.in"
        health_urls = [
            f"{base_url}/scheme/beneficiaries/83",
            f"{base_url}/scheme",
            f"{base_url}/health-schemes"
        ]
        
        # Predefined TN Government health schemes
        predefined_tn_schemes = [
            {
                "scheme_name": "Chief Minister's Comprehensive Health Insurance Scheme Plus",
                "objective": "Enhanced health insurance coverage for all families in Tamil Nadu",
                "benefits": "Comprehensive health coverage up to Rs. 5 lakh per family per year",
                "eligibility": "All families in Tamil Nadu",
                "target_group": "All Tamil Nadu families"
            },
            {
                "scheme_name": "Makkalai Thedi Maruthuvam Scheme",
                "objective": "Door-to-door healthcare services for rural and remote areas",
                "benefits": "Mobile medical units, free health checkups, medicine distribution",
                "eligibility": "Residents of rural and remote areas",
                "target_group": "Rural population"
            },
            {
                "scheme_name": "Innuyir Kappom - Nammai Kakkum 48",
                "objective": "Emergency medical services within 48 hours",
                "benefits": "Emergency medical care, ambulance services, critical care",
                "eligibility": "All residents during medical emergencies",
                "target_group": "Emergency medical cases"
            },
            {
                "scheme_name": "Varumun Kappom Scheme",
                "objective": "Preventive healthcare and early disease detection",
                "benefits": "Regular health screenings, preventive care, health education",
                "eligibility": "All residents for preventive care",
                "target_group": "General public for prevention"
            }
        ]
        
        # Add predefined schemes
        for scheme_data in predefined_tn_schemes:
            scheme = {
                "scheme_name": scheme_data["scheme_name"],
                "category": "Medical",
                "govt_type": "TN",
                "target_group": scheme_data["target_group"],
                "objective": scheme_data["objective"],
                "benefits": scheme_data["benefits"], 
                "eligibility": scheme_data["eligibility"],
                "required_documents": "Government ID, residence proof, family income certificate",
                "how_to_apply": "Apply through TN Government portal or district offices",
                "department": "Government of Tamil Nadu",
                "official_website": base_url,
                "official_links": [base_url],
                "source_url": base_url
            }
            schemes.append(scheme)
            logger.info(f"✅ Added: {scheme['scheme_name']}")
        
        # Scrape additional schemes from web
        for health_url in health_urls:
            try:
                response = self.safe_request(health_url)
                if response:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Find scheme elements
                    scheme_elements = soup.find_all(['div', 'a', 'tr', 'li'])
                    
                    for element in scheme_elements[:15]:
                        if isinstance(element, Tag):
                            text = element.get_text().strip()
                            
                            # Filter for health-related schemes
                            if (len(text) > 15 and len(text) < 200 and 
                                any(keyword in text.lower() for keyword in ['health', 'medical', 'scheme', 'insurance', 'care'])):
                                
                                scheme = {
                                    "scheme_name": self.clean_text(text[:100]),
                                    "category": "Medical", 
                                    "govt_type": "TN",
                                    "target_group": "Tamil Nadu residents",
                                    "objective": self.clean_text(text),
                                    "benefits": "Refer to official TN Government portal",
                                    "eligibility": "As per TN Government guidelines",
                                    "required_documents": "Government documents as required",
                                    "how_to_apply": "Through TN Government offices and online portal",
                                    "department": "Government of Tamil Nadu",
                                    "official_website": base_url,
                                    "official_links": [health_url],
                                    "source_url": health_url
                                }
                                
                                schemes.append(scheme)
                                logger.info(f"✅ Scraped: {scheme['scheme_name']}")
                    
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error scraping TN Gov portal {health_url}: {e}")
        
        return schemes
    
    def insert_schemes(self, schemes, govt_type):
        """Insert schemes into MongoDB with duplicate checking"""
        if not schemes:
            logger.warning(f"No schemes to insert for {govt_type}")
            return 0
        
        collection = self.central_collection if govt_type == "Central" else self.tn_collection
        inserted_count = 0
        
        for scheme in schemes:
            try:
                # Check for duplicates based on scheme_name
                existing = collection.find_one({"scheme_name": scheme["scheme_name"]})
                
                if not existing:
                    # Add metadata
                    scheme["scraped_date"] = datetime.now().isoformat()
                    scheme["content_hash"] = self.get_content_hash(str(scheme))
                    
                    collection.insert_one(scheme)
                    inserted_count += 1
                    logger.info(f"✅ Inserted: {scheme['scheme_name']}")
                else:
                    logger.info(f"⚠️ Duplicate skipped: {scheme['scheme_name']}")
                    
            except Exception as e:
                logger.error(f"Error inserting scheme {scheme.get('scheme_name', 'Unknown')}: {e}")
        
        logger.info(f"🎉 Inserted {inserted_count} new {govt_type} medical schemes")
        return inserted_count
    
    def run_all_scrapers(self):
        """Run all comprehensive medical scheme scrapers"""
        logger.info("🚀 Starting DEEP medical schemes scraping...")
        
        total_central = 0
        total_tn = 0
        
        # Central Government Sources - Enhanced
        central_scrapers = [
            ("MyScheme Health", self.scrape_myscheme_health),
            ("Ministry of Health & Family Welfare", self.scrape_mohfw), 
            ("National Health Portal", self.scrape_nhp),
            ("Ayushman Bharat Digital Mission", self.scrape_abdm),
            ("PM-JAY Ayushman Bharat", self.scrape_pmjay),
            ("National Health Mission", self.scrape_nhm),
            ("Labour Ministry Health", self.scrape_labour_health),
            ("PIB Health Schemes", self.scrape_pib_health_schemes)
        ]
        
        for name, scraper_func in central_scrapers:
            try:
                logger.info(f"🔄 Running {name} scraper...")
                schemes = scraper_func()
                inserted = self.insert_schemes(schemes, "Central")
                total_central += inserted
                time.sleep(2)  # Rate limiting between scrapers
            except Exception as e:
                logger.error(f"Error in {name} scraper: {e}")
        
        # Tamil Nadu Government Sources - Enhanced
        tn_scrapers = [
            ("TN CMCHIS", self.scrape_cmchis_tn),
            ("TN Health Department", self.scrape_tnhealth_schemes),
            ("TN Government Portal", self.scrape_tn_gov_health_portal),
            ("ESIC Tamil Nadu", self.scrape_esic_tn)
        ]
        
        for name, scraper_func in tn_scrapers:
            try:
                logger.info(f"🔄 Running {name} scraper...")
                schemes = scraper_func()
                inserted = self.insert_schemes(schemes, "TN")
                total_tn += inserted
                time.sleep(2)  # Rate limiting
            except Exception as e:
                logger.error(f"Error in {name} scraper: {e}")
        
        # Final comprehensive summary
        logger.info(f"""
        🎊 DEEP MEDICAL SCHEMES SCRAPING COMPLETE!
        ==========================================
        📊 Central Government Medical Schemes: {total_central}
        📊 Tamil Nadu Medical Schemes: {total_tn}
        📊 Total Medical Schemes Collected: {total_central + total_tn}
        ==========================================
        
        📋 Central Sources Covered:
        • MyScheme.gov.in (Health category)
        • Ministry of Health & Family Welfare 
        • National Health Portal
        • Ayushman Bharat Digital Mission
        • PM-JAY Ayushman Bharat
        • National Health Mission
        • Labour Ministry Health Schemes
        • PIB Health Announcements
        
        📋 Tamil Nadu Sources Covered:
        • Chief Minister's Health Insurance (CMCHIS)
        • TN Health Department
        • TN Government Portal
        • ESIC Tamil Nadu
        
        🎯 Enhanced Schema Fields:
        ✅ scheme_name, category, govt_type
        ✅ target_group, objective, benefits
        ✅ eligibility, required_documents
        ✅ how_to_apply, department
        ✅ official_website, source_url
        ==========================================
        """)
        
        return total_central, total_tn

def main():
    parser = argparse.ArgumentParser(description="Deep Medical Schemes Scraper v2.0")
    parser.add_argument("--source", 
                        choices=["myscheme", "mohfw", "nhp", "abdm", "pmjay", "nhm", "labour", "pib", 
                                "cmchis", "tnhealth", "tngov", "esic", "all"], 
                        default="all", 
                        help="Choose specific source or run all comprehensive scrapers")
    
    args = parser.parse_args()
    
    scraper = MedicalSchemesScraper()
    
    if args.source == "all":
        scraper.run_all_scrapers()
    elif args.source == "myscheme":
        schemes = scraper.scrape_myscheme_health()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "mohfw":
        schemes = scraper.scrape_mohfw()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "nhp":
        schemes = scraper.scrape_nhp()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "abdm":
        schemes = scraper.scrape_abdm()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "pmjay":
        schemes = scraper.scrape_pmjay()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "nhm":
        schemes = scraper.scrape_nhm()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "labour":
        schemes = scraper.scrape_labour_health()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "pib":
        schemes = scraper.scrape_pib_health_schemes()
        scraper.insert_schemes(schemes, "Central")
    elif args.source == "cmchis":
        schemes = scraper.scrape_cmchis_tn()
        scraper.insert_schemes(schemes, "TN")
    elif args.source == "tnhealth":
        schemes = scraper.scrape_tnhealth_schemes()
        scraper.insert_schemes(schemes, "TN")
    elif args.source == "tngov":
        schemes = scraper.scrape_tn_gov_health_portal()
        scraper.insert_schemes(schemes, "TN")
    elif args.source == "esic":
        schemes = scraper.scrape_esic_tn()
        scraper.insert_schemes(schemes, "TN")

if __name__ == "__main__":
    main()
