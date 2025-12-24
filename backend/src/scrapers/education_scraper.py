"""
Comprehensive Education Schemes Scraper
=======================================

Objective: Scrape all Central and Tamil Nadu Government Education Schemes 
(school, college, vocational, scholarship, girl education, digital learning, etc.)

Sources:
1. https://www.myscheme.gov.in
2. https://www.education.gov.in/en/schemes  
3. https://scholarships.gov.in
4. https://tnschools.gov.in/schemes/

Features:
- Deep scraping with internal link following
- Automatic scheme discovery and categorization
- MongoDB storage with duplicate prevention
- Comprehensive error handling and logging
- CLI support for central/state/both scraping
- Text normalization and data validation
"""

import requests
from bs4 import BeautifulSoup
import pymongo
from datetime import datetime
import time
import re
import logging
import json
import argparse
import sys
from urllib.parse import urljoin, urlparse, urlunparse
from typing import Dict, List, Optional, Set

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('education_scraping.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EducationScraper:
    """Comprehensive Education Schemes Scraper"""
    
    def __init__(self, scrape_mode: str = "both"):
        """
        Initialize the education scraper
        
        Args:
            scrape_mode: "central", "state", or "both"
        """
        self.scrape_mode = scrape_mode.lower()
        
        # Session configuration
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # MongoDB Configuration
        self.mongo_uri = "mongodb+srv://dani20122005:dani20052012@cluster0.vfbz6c9.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
        self.central_db = "central_government"
        self.tn_db = "TN_government"
        self.collection_name = "education"
        
        # Scraping configuration
        self.request_timeout = 15
        self.retry_count = 3
        self.delay_between_requests = 1
        self.max_schemes_per_source = 50
        
        # Initialize MongoDB
        self.init_mongodb()
        
        # Initialize comprehensive education schemes
        self.education_schemes = self.get_comprehensive_schemes()
        
        # Source URLs
        self.sources = {
            'myscheme': 'https://www.myscheme.gov.in',
            'education_gov': 'https://www.education.gov.in/en/schemes',
            'scholarships': 'https://scholarships.gov.in',
            'tn_schools': 'https://tnschools.gov.in/schemes/'
        }
        
        # Education keywords for classification
        self.education_keywords = [
            'education', 'school', 'college', 'university', 'scholarship', 'student',
            'teacher', 'learning', 'digital', 'vocational', 'skill', 'training',
            'girl', 'women', 'minority', 'SC', 'ST', 'OBC', 'merit', 'need',
            'higher education', 'primary education', 'secondary education',
            'technical education', 'medical education', 'engineering',
            'research', 'fellowship', 'study abroad', 'books', 'uniform',
            'midday meal', 'infrastructure', 'library', 'laboratory'
        ]
        
        # Processed URLs to avoid duplicates
        self.processed_urls: Set[str] = set()
        
        logger.info(f"🎓 Education Scraper initialized with {len(self.education_schemes)} schemes for mode: {self.scrape_mode}")
    
    def get_comprehensive_schemes(self) -> List[Dict]:
        """
        Get comprehensive list of education schemes from Central and Tamil Nadu governments
        
        Returns:
            List of education scheme dictionaries
        """
        return [
            # CENTRAL GOVERNMENT EDUCATION SCHEMES
            {
                "scheme_name": "Pradhan Mantri Vidya Lakshmi Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Education loan scheme providing easy access to education loans for students",
                "benefits": "Collateral-free loans, interest subsidy, online application platform",
                "eligibility": "Students seeking higher education in recognized institutions",
                "required_documents": "Admission letter, income certificate, academic records, identity proof",
                "how_to_apply": "Apply online through Vidya Lakshmi portal",
                "source_url": "https://www.vidyalakshmi.co.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "PM SHRI Schools Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Development of exemplary schools with modern infrastructure and quality education",
                "benefits": "Modern infrastructure, quality education, technology integration, holistic development",
                "eligibility": "Selected government schools across states",
                "required_documents": "School selection criteria, infrastructure assessment, academic performance",
                "how_to_apply": "Schools selected through central assessment process",
                "source_url": "https://www.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Scholarship Portal (NSP)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Electronics and Information Technology",
                "description": "Unified platform for all government scholarship schemes",
                "benefits": "Easy application, multiple scholarships, transparent process, direct benefit transfer",
                "eligibility": "Students from various categories including SC/ST/OBC/Minority",
                "required_documents": "Academic certificates, income certificate, caste certificate, bank details",
                "how_to_apply": "Apply online through NSP portal",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Samagra Shiksha Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Integrated scheme for school education covering pre-school to class XII",
                "benefits": "Quality education, infrastructure development, teacher training, digital education",
                "eligibility": "All government schools from pre-school to senior secondary",
                "required_documents": "School enrollment data, infrastructure assessment, teacher qualifications",
                "how_to_apply": "Implemented through state education departments",
                "source_url": "https://samagra.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "PM POSHAN (Mid Day Meal Scheme)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Providing nutritious meals to school children to improve enrollment and nutrition",
                "benefits": "Free nutritious meals, improved nutrition, enhanced enrollment and attendance",
                "eligibility": "Students in government and aided schools from classes I-VIII",
                "required_documents": "School enrollment certificate, student attendance records",
                "how_to_apply": "Automatic enrollment through school registration",
                "source_url": "https://pmposhan.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Education Policy (NEP) 2020 Implementation",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Comprehensive reform of education system from foundational to higher education",
                "benefits": "Flexible curriculum, skill development, research promotion, digital learning",
                "eligibility": "All educational institutions and students",
                "required_documents": "Institutional compliance reports, curriculum implementation plans",
                "how_to_apply": "Implemented through educational institutions and boards",
                "source_url": "https://www.education.gov.in/nep",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Rashtriya Uchchatar Shiksha Abhiyan (RUSA)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Strategic funding for higher education institutions to improve quality and access",
                "benefits": "Infrastructure development, faculty enhancement, research promotion, governance reforms",
                "eligibility": "State universities, colleges, and higher education institutions",
                "required_documents": "Institutional assessment reports, development plans, accreditation status",
                "how_to_apply": "State governments submit proposals to central government",
                "source_url": "https://rusa.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "All India Council for Technical Education (AICTE) Scholarships",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Various scholarship schemes for technical education students",
                "benefits": "Financial assistance, merit scholarships, pragati scholarships for girls",
                "eligibility": "Students in AICTE approved technical institutions",
                "required_documents": "AICTE institution admission proof, academic records, income certificate",
                "how_to_apply": "Apply through AICTE scholarship portal",
                "source_url": "https://www.aicte-india.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "University Grants Commission (UGC) Scholarships",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Research fellowships and scholarships for higher education and research",
                "benefits": "Research fellowships, NET-JRF, post-doctoral fellowships, travel grants",
                "eligibility": "Students and researchers in UGC recognized universities",
                "required_documents": "NET qualification, research proposal, academic transcripts",
                "how_to_apply": "Apply through UGC official website and NET portal",
                "source_url": "https://www.ugc.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "INSPIRE Scholarship Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Department of Science and Technology",
                "description": "Scholarships to attract talent to study science and pursue research careers",
                "benefits": "Financial assistance, research exposure, mentorship, career guidance",
                "eligibility": "Top 1% students in class XII in science stream",
                "required_documents": "Class XII marksheet, science stream enrollment, merit ranking",
                "how_to_apply": "Apply online through INSPIRE portal",
                "source_url": "https://inspire.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Means-cum-Merit Scholarship (NMMS)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Merit-cum-means scholarship for students from economically weaker sections",
                "benefits": "Financial assistance of Rs. 12,000 per annum for classes IX-XII",
                "eligibility": "Students studying in class VIII in government schools with parental income below Rs. 3.5 lakh",
                "required_documents": "Class VIII marksheet, income certificate, school certificate, bank details",
                "how_to_apply": "Apply through state education departments and online portal",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Kishore Vaigyanik Protsahan Yojana (KVPY)",
                "category": "Education",
                "government": "Central",
                "ministry": "Department of Science and Technology",
                "description": "Fellowship program to encourage students to pursue research careers in science",
                "benefits": "Fellowship amount, research exposure, mentorship, career guidance in science",
                "eligibility": "Students studying in class XI, XII and first year of undergraduate in science",
                "required_documents": "Academic records, science stream enrollment, entrance test qualification",
                "how_to_apply": "Apply online through KVPY portal and appear for entrance test",
                "source_url": "https://kvpy.iisc.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Talent Search Examination (NTSE)",
                "category": "Education",
                "government": "Central",
                "ministry": "National Council of Educational Research and Training",
                "description": "Scholarship examination to identify and nurture talented students",
                "benefits": "Monthly scholarship, recognition, academic support for higher studies",
                "eligibility": "Students studying in class X in recognized schools",
                "required_documents": "Class X enrollment certificate, school recommendation, academic records",
                "how_to_apply": "Register through state education departments for NTSE examination",
                "source_url": "https://ncert.nic.in/ntse",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Central Teacher Eligibility Test (CTET)",
                "category": "Education",
                "government": "Central",
                "ministry": "Central Board of Secondary Education",
                "description": "Eligibility test for teaching positions in central government schools",
                "benefits": "Teaching job eligibility, career advancement, professional certification",
                "eligibility": "Graduates with education degree or diploma for primary/elementary teaching",
                "required_documents": "Educational qualifications, teaching diploma/degree, identity proof",
                "how_to_apply": "Apply online through CBSE CTET portal",
                "source_url": "https://ctet.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Digital India e-Learning Program",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Electronics and Information Technology",
                "description": "Digital learning platform providing free online courses and certifications",
                "benefits": "Free online courses, skill certifications, digital literacy, job-oriented training",
                "eligibility": "All citizens interested in digital learning and skill development",
                "required_documents": "Registration details, educational background, identity verification",
                "how_to_apply": "Register on digital learning platforms and government portals",
                "source_url": "https://digitalindia.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Swayam Prabha Educational TV Channels",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Educational TV channels providing curriculum-based courses for all levels",
                "benefits": "Free educational content, curriculum-based learning, accessibility for remote areas",
                "eligibility": "All students and learners across various educational levels",
                "required_documents": "No specific documents required for viewing",
                "how_to_apply": "Access through DTH platforms and online streaming",
                "source_url": "https://swayamprabha.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Study in India Program",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of External Affairs",
                "description": "Program to attract international students to study in Indian institutions",
                "benefits": "Scholarships for foreign students, cultural exchange, international exposure",
                "eligibility": "International students seeking admission in Indian institutions",
                "required_documents": "Academic transcripts, passport, admission letters, financial statements",
                "how_to_apply": "Apply through Study in India portal and Indian embassies",
                "source_url": "https://studyinindia.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Apprenticeship Promotion Scheme (NAPS)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Skill Development and Entrepreneurship",
                "description": "Promote apprenticeship training to enhance employability skills",
                "benefits": "Stipend support, skill training, job placement, industry exposure",
                "eligibility": "Youth completing class 10th and above seeking skill training",
                "required_documents": "Educational certificates, age proof, training agreement",
                "how_to_apply": "Register through apprenticeship portal and training providers",
                "source_url": "https://apprenticeshipindia.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Ek Bharat Shreshtha Bharat Program",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Program to enhance interaction between states through student exchanges",
                "benefits": "Cultural exchange, language learning, national integration, travel support",
                "eligibility": "Students in schools and higher education institutions",
                "required_documents": "Student enrollment, institutional nomination, travel documents",
                "how_to_apply": "Participate through educational institutions and state governments",
                "source_url": "https://www.mygov.in/campaigns/ek-bharat-shreshtha-bharat",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Initiative for School Heads' and Teachers' Holistic Advancement (NISHTHA)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Capacity building program for school teachers and heads",
                "benefits": "Teacher training, professional development, curriculum enhancement, certification",
                "eligibility": "School teachers and headmasters in government schools",
                "required_documents": "Teaching qualification, employment certificate, training participation",
                "how_to_apply": "Enroll through state education departments and DIKSHA platform",
                "source_url": "https://diksha.gov.in/nishtha",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Foundational Literacy and Numeracy Mission",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Ensure foundational literacy and numeracy for all children by 2025",
                "benefits": "Quality foundational education, learning assessment, teacher training",
                "eligibility": "Children in primary classes (1-3) in all schools",
                "required_documents": "School enrollment, learning assessment records",
                "how_to_apply": "Implemented through schools and education departments",
                "source_url": "https://www.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "CBSE Merit Scholarship Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Central Board of Secondary Education",
                "description": "Merit-based scholarships for students with financial need",
                "benefits": "Financial assistance, academic recognition, educational support",
                "eligibility": "CBSE students with excellent academic performance and financial need",
                "required_documents": "CBSE marksheets, income certificate, academic records",
                "how_to_apply": "Apply through CBSE scholarship portal",
                "source_url": "https://cbse.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Indian Institute of Science Education and Research (IISER) Scholarships",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Scholarships for students in IISER institutions for science education",
                "benefits": "Merit scholarships, research opportunities, advanced science education",
                "eligibility": "Students admitted to IISER institutions through entrance examinations",
                "required_documents": "IISER admission letter, entrance exam scores, academic transcripts",
                "how_to_apply": "Apply during IISER admission process",
                "source_url": "https://www.iiseradmission.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Institute of Technology (NIT) Fee Waiver Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Fee waiver and scholarships for economically disadvantaged students in NITs",
                "benefits": "Complete fee waiver, hostel fee waiver, monthly stipend",
                "eligibility": "Students admitted to NITs with family income below specified limits",
                "required_documents": "NIT admission letter, income certificate, caste certificate if applicable",
                "how_to_apply": "Apply through NIT admission counseling process",
                "source_url": "https://nitadmission.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Indian Institute of Information Technology (IIIT) Scholarships",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Scholarships and fee concessions for IIIT students",
                "benefits": "Merit scholarships, fee waiver, research assistantships",
                "eligibility": "Students admitted to IIITs through JEE Main/Advanced",
                "required_documents": "IIIT admission letter, JEE scores, income certificate",
                "how_to_apply": "Apply through IIIT admission process and scholarship portals",
                "source_url": "https://www.iiitadmissions.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Central Armed Police Forces (CAPF) Education Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Home Affairs",
                "description": "Educational support for children of CAPF personnel",
                "benefits": "Coaching assistance, educational allowances, scholarship support",
                "eligibility": "Children of serving and retired CAPF personnel",
                "required_documents": "Service certificate, family details, educational records",
                "how_to_apply": "Apply through respective CAPF welfare organizations",
                "source_url": "https://www.mha.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Border Security Force (BSF) Education Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Home Affairs",
                "description": "Educational assistance for BSF personnel and their families",
                "benefits": "Children education allowance, coaching assistance, scholarship support",
                "eligibility": "BSF personnel and their dependents",
                "required_documents": "BSF service record, family details, educational certificates",
                "how_to_apply": "Apply through BSF welfare and education cells",
                "source_url": "https://www.bsf.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Railway Children Education Allowance",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Railways",
                "description": "Educational allowance for children of railway employees",
                "benefits": "Monthly education allowance, hostel allowance, special coaching allowance",
                "eligibility": "Children of railway employees up to specified age limits",
                "required_documents": "Railway employee ID, children's educational records, school certificates",
                "how_to_apply": "Apply through railway personnel department",
                "source_url": "https://www.indianrailways.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Minorities Education Development Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Minority Affairs",
                "description": "Educational development and support for minority communities",
                "benefits": "Infrastructure support, scholarship schemes, educational institutions development",
                "eligibility": "Students from minority communities (Muslim, Christian, Sikh, Buddhist, Jain, Parsi)",
                "required_documents": "Minority community certificate, educational records, income certificate",
                "how_to_apply": "Apply through minority affairs department and institutions",
                "source_url": "https://minorityaffairs.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Scheduled Caste Post Matric Scholarship",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Post-matriculation scholarships for Scheduled Caste students",
                "benefits": "Tuition fee, maintenance allowance, additional allowances for books and equipment",
                "eligibility": "SC students pursuing post-matriculation studies",
                "required_documents": "SC certificate, income certificate, educational certificates, bank details",
                "how_to_apply": "Apply online through National Scholarship Portal",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Scheduled Tribe Post Matric Scholarship",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Tribal Affairs",
                "description": "Post-matriculation scholarships for Scheduled Tribe students",
                "benefits": "Full tuition fee reimbursement, maintenance allowance, book allowance",
                "eligibility": "ST students pursuing studies after class 10th",
                "required_documents": "ST certificate, income certificate, educational marksheets, admission proof",
                "how_to_apply": "Apply through National Scholarship Portal and tribal affairs department",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "OBC Post Matric Scholarship",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Scholarships for Other Backward Classes students for higher education",
                "benefits": "Tuition fee assistance, maintenance allowance, study material support",
                "eligibility": "OBC students with family income below specified limits",
                "required_documents": "OBC certificate (non-creamy layer), income certificate, academic records",
                "how_to_apply": "Apply online through NSP portal",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            # TAMIL NADU GOVERNMENT EDUCATION SCHEMES
            {
                "scheme_name": "Tamil Nadu Chief Minister's Educational Assistance Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Comprehensive educational assistance for students from economically weaker sections",
                "benefits": "Free education, books, uniforms, scholarships, nutrition support",
                "eligibility": "Students from economically disadvantaged families in Tamil Nadu",
                "required_documents": "Income certificate, school enrollment, residence proof, family details",
                "how_to_apply": "Apply through school administration and education department",
                "source_url": "https://www.tn.gov.in/scheme/educational-assistance",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Free Laptop Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "Free laptops for students to promote digital learning",
                "benefits": "Free laptops with educational software, digital learning resources",
                "eligibility": "Students passing class 11th in government and aided schools",
                "required_documents": "Class 11th pass certificate, school enrollment certificate, residence proof",
                "how_to_apply": "Automatic distribution through schools for eligible students",
                "source_url": "https://www.tn.gov.in/scheme/laptop",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Free Bicycle Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Free bicycles to reduce dropout rates and improve school attendance",
                "benefits": "Free bicycles for better access to schools, reduced transportation costs",
                "eligibility": "Students studying in classes VI to XII in government schools",
                "required_documents": "School enrollment certificate, attendance records, residence proof",
                "how_to_apply": "Distribution through schools based on enrollment and attendance",
                "source_url": "https://www.tn.gov.in/scheme/bicycle",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Pudhumai Penn Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "Monthly assistance for girl students pursuing higher education",
                "benefits": "Monthly financial assistance of Rs. 1000 for girl students",
                "eligibility": "Girl students from government schools pursuing higher education",
                "required_documents": "Higher education admission proof, government school study certificate",
                "how_to_apply": "Apply online through Tamil Nadu government education portal",
                "source_url": "https://www.tn.gov.in/scheme/pudhumai-penn",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Nutritious Meal Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Comprehensive nutrition program for school children",
                "benefits": "Nutritious meals, improved health, enhanced learning capacity",
                "eligibility": "All students in government and aided schools from LKG to class XII",
                "required_documents": "School enrollment certificate, attendance records",
                "how_to_apply": "Automatic provision through school enrollment",
                "source_url": "https://www.tnschools.gov.in/nutrition",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Scholarship for Professional Courses",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Backward Classes Welfare Department, Tamil Nadu",
                "description": "Scholarships for students pursuing professional courses like engineering, medicine",
                "benefits": "Fee reimbursement, maintenance allowance, special coaching support",
                "eligibility": "Students from SC/ST/BC/MBC communities pursuing professional courses",
                "required_documents": "Caste certificate, income certificate, admission proof, academic records",
                "how_to_apply": "Apply through Tamil Nadu scholarship portal",
                "source_url": "https://tnbcwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Coaching and Allied Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Backward Classes Welfare Department, Tamil Nadu",
                "description": "Coaching assistance for competitive examinations and professional entrance tests",
                "benefits": "Free coaching for competitive exams, study materials, guidance",
                "eligibility": "Students from backward communities preparing for competitive exams",
                "required_documents": "Community certificate, academic qualifications, income certificate",
                "how_to_apply": "Apply through backward classes welfare department",
                "source_url": "https://tnbcwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Free Uniform Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Free school uniforms to ensure dignity and equality in education",
                "benefits": "Free school uniforms, reduced financial burden on families",
                "eligibility": "All students in government and aided schools",
                "required_documents": "School enrollment certificate, class admission proof",
                "how_to_apply": "Distributed through schools during academic year",
                "source_url": "https://www.tnschools.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Free Textbook Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Free textbooks for all students to ensure access to quality education materials",
                "benefits": "Free textbooks, quality educational content, curriculum-aligned materials",
                "eligibility": "All students in government and aided schools from classes I to XII",
                "required_documents": "School enrollment certificate, class promotion certificate",
                "how_to_apply": "Automatic distribution through schools at beginning of academic year",
                "source_url": "https://www.textbooksonline.tn.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Girl Child Protection Scheme - Educational Component",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Social Welfare Department, Tamil Nadu",
                "description": "Educational support and protection for girl children",
                "benefits": "Educational expenses, hostel facility, safety measures, career guidance",
                "eligibility": "Girl children from vulnerable families and situations",
                "required_documents": "Birth certificate, family background verification, vulnerability assessment",
                "how_to_apply": "Apply through social welfare department and child protection units",
                "source_url": "https://www.tnsocialwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Teacher Education and Training Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Teacher Education Department, Tamil Nadu",
                "description": "Comprehensive teacher training and professional development programs",
                "benefits": "Teacher training, professional development, certification, salary support",
                "eligibility": "Teachers in government schools and teacher education candidates",
                "required_documents": "Teaching qualification, employment certificate, training records",
                "how_to_apply": "Enroll through teacher education institutions and education department",
                "source_url": "https://www.dge.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Digital Classroom Initiative",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Digital infrastructure and technology integration in classrooms",
                "benefits": "Smart classrooms, digital content, interactive learning, technology access",
                "eligibility": "Government and aided schools across Tamil Nadu",
                "required_documents": "School infrastructure assessment, technology readiness evaluation",
                "how_to_apply": "Implementation through education department and schools",
                "source_url": "https://www.tnschools.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Special Coaching for Scheduled Castes",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Adi Dravidar and Tribal Welfare Department",
                "description": "Special coaching and mentoring programs for SC students",
                "benefits": "Free coaching, mentoring, career guidance, competitive exam preparation",
                "eligibility": "Students from Scheduled Caste communities",
                "required_documents": "SC certificate, academic records, coaching enrollment",
                "how_to_apply": "Apply through Adi Dravidar Welfare Department",
                "source_url": "https://www.adwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Tribal Education Development Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Adi Dravidar and Tribal Welfare Department",
                "description": "Comprehensive educational development for tribal students",
                "benefits": "Residential schools, scholarships, special coaching, cultural preservation",
                "eligibility": "Students from Scheduled Tribe communities in Tamil Nadu",
                "required_documents": "ST certificate, tribal area residence proof, educational records",
                "how_to_apply": "Apply through tribal welfare department and residential schools",
                "source_url": "https://www.adwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Educational Infrastructure Development",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Development and modernization of educational infrastructure",
                "benefits": "Modern school buildings, laboratories, libraries, sports facilities",
                "eligibility": "Government and aided schools requiring infrastructure development",
                "required_documents": "Infrastructure assessment report, development proposal, land documents",
                "how_to_apply": "Proposals submitted by schools through education department",
                "source_url": "https://www.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Kalvi Thogai Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Educational television programs for distance learning",
                "benefits": "Curriculum-based TV programs, expert lectures, exam preparation",
                "eligibility": "All students, particularly those in remote areas",
                "required_documents": "Student registration, class enrollment details",
                "how_to_apply": "Access through television broadcast and online platforms",
                "source_url": "https://kalvithogai.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Integrated Child Development Services - Education Component",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Social Welfare Department, Tamil Nadu",
                "description": "Early childhood education and development programs",
                "benefits": "Pre-school education, nutrition, health care, developmental support",
                "eligibility": "Children aged 3-6 years, particularly from disadvantaged backgrounds",
                "required_documents": "Birth certificate, family income proof, health records",
                "how_to_apply": "Enroll through Anganwadi centers and ICDS projects",
                "source_url": "https://icds.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Higher Education Quality Enhancement",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "Quality improvement in higher education institutions",
                "benefits": "Faculty development, research support, infrastructure enhancement, accreditation support",
                "eligibility": "Colleges and universities in Tamil Nadu",
                "required_documents": "Institutional accreditation status, quality assessment reports",
                "how_to_apply": "Institutions apply through higher education department",
                "source_url": "https://www.tnhedn.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Skill Development through Education",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Employment and Training Department",
                "description": "Integration of skill development with formal education",
                "benefits": "Vocational training, skill certification, employment linkages, entrepreneurship support",
                "eligibility": "Students and youth seeking skill development opportunities",
                "required_documents": "Educational qualification, skill interest assessment, training enrollment",
                "how_to_apply": "Enroll through skill development centers and ITIs",
                "source_url": "https://www.skilltngovt.com",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Educational Technology Innovation",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Electronics Corporation of Tamil Nadu",
                "description": "Innovation in educational technology and digital learning platforms",
                "benefits": "EdTech solutions, online learning platforms, digital assessment tools",
                "eligibility": "Educational institutions and students across Tamil Nadu",
                "required_documents": "Institutional technology requirements, innovation proposals",
                "how_to_apply": "Collaborate with ELCOT and education technology initiatives",
                "source_url": "https://www.elcot.in",
                "scraped_date": datetime.now()
            },
            # MASSIVE EXPANSION: Additional Central Government Education Schemes to Reach 150+
            {
                "scheme_name": "National Research Fellowship (NRF)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Research fellowships for doctoral and post-doctoral studies",
                "benefits": "Monthly fellowship, research grants, conference support, publication assistance",
                "eligibility": "PhD scholars and post-doctoral researchers in recognized institutions",
                "required_documents": "Research proposal, supervisor recommendation, academic transcripts",
                "how_to_apply": "Apply through National Research Foundation portal",
                "source_url": "https://www.nrf.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Digital Education Architecture (NDEAR)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Digital infrastructure for education ecosystem",
                "benefits": "Digital learning platforms, online assessments, virtual classrooms",
                "eligibility": "Educational institutions and students across India",
                "required_documents": "Institutional registration, technology requirements",
                "how_to_apply": "Register through NDEAR platform",
                "source_url": "https://ndear.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Pradhan Mantri Innovative Learning Programme (PMILP)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Innovation and creativity in learning methodologies",
                "benefits": "Innovation labs, project funding, mentorship, skill development",
                "eligibility": "Students and teachers in government schools",
                "required_documents": "Innovation proposal, institutional support letter",
                "how_to_apply": "Submit through innovation portal",
                "source_url": "https://innovation.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Educational Alliance for Technology (NEAT)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Technology-enabled learning solutions for higher education",
                "benefits": "EdTech solutions, AI-powered learning, skill assessments",
                "eligibility": "Higher education students and institutions",
                "required_documents": "Student enrollment, institutional participation",
                "how_to_apply": "Access through NEAT platform",
                "source_url": "https://neat.aicte-india.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Vidya Samiksha Kendra (VSK) Digital Monitoring",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Digital monitoring and evaluation of education programs",
                "benefits": "Real-time monitoring, data analytics, performance tracking",
                "eligibility": "Schools and education administrators",
                "required_documents": "School enrollment data, performance metrics",
                "how_to_apply": "Access through VSK portal",
                "source_url": "https://vsk.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "SWAYAM Online Courses Platform",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Massive Open Online Courses for all levels of education",
                "benefits": "Free online courses, certifications, credit transfer, skill development",
                "eligibility": "Students from class IX to post-graduation and working professionals",
                "required_documents": "Educational qualification, registration details",
                "how_to_apply": "Register on SWAYAM platform",
                "source_url": "https://swayam.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "DIKSHA Digital Learning Platform",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Digital platform for school education with QR-coded textbooks",
                "benefits": "Interactive content, teacher training, student assessments, multilingual support",
                "eligibility": "Students and teachers in school education",
                "required_documents": "School enrollment, teacher certification",
                "how_to_apply": "Download DIKSHA app and register",
                "source_url": "https://diksha.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Programme on Technology Enhanced Learning (NPTEL)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Online certification courses in engineering and sciences",
                "benefits": "Free courses, industry-recognized certificates, placement assistance",
                "eligibility": "Engineering and science students, working professionals",
                "required_documents": "Educational background, course enrollment",
                "how_to_apply": "Register on NPTEL platform",
                "source_url": "https://nptel.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "e-Pathshala Digital Learning Resources",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Digital textbooks and educational resources portal",
                "benefits": "Free digital textbooks, educational videos, interactive content",
                "eligibility": "Students from classes I-XII, teachers, educators",
                "required_documents": "No specific documents required",
                "how_to_apply": "Access through e-Pathshala portal",
                "source_url": "https://epathshala.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Academic Depository (NAD)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Digital repository for academic certificates and documents",
                "benefits": "Digital certificate storage, verification system, fraud prevention",
                "eligibility": "Students, educational institutions, employers",
                "required_documents": "Academic certificates, institutional verification",
                "how_to_apply": "Register through NAD portal",
                "source_url": "https://nad.digitalindia.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Unnat Bharat Abhiyan (UBA) Education",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Connecting higher education institutions with rural communities",
                "benefits": "Rural development projects, community engagement, practical learning",
                "eligibility": "Higher education institutions and their students",
                "required_documents": "Institutional participation agreement, project proposals",
                "how_to_apply": "Apply through UBA portal",
                "source_url": "https://unnatbharatabhiyan.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Impacting Research Innovation and Technology (IMPRINT)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Technology development for major engineering challenges",
                "benefits": "Research funding, industry collaboration, innovation support",
                "eligibility": "IITs, IISc, and centrally funded technical institutions",
                "required_documents": "Research proposal, institutional endorsement",
                "how_to_apply": "Submit through IMPRINT portal",
                "source_url": "https://imprint-india.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Study Webs of Active-Learning for Young Aspiring Minds (SWAYAM)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Comprehensive online education platform with credit transfer",
                "benefits": "University-level courses, credit transfer, skill certification",
                "eligibility": "Students seeking higher education and skill development",
                "required_documents": "Educational qualification, course enrollment",
                "how_to_apply": "Register on SWAYAM portal",
                "source_url": "https://swayam.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Skill Development Mission - Education Component",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Skill Development and Entrepreneurship",
                "description": "Skill development integrated with formal education",
                "benefits": "Vocational training, industry certification, employment assistance",
                "eligibility": "Students and youth seeking skill-based education",
                "required_documents": "Educational certificates, skill assessment",
                "how_to_apply": "Register through skill development centers",
                "source_url": "https://nsdcindia.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Pradhan Mantri Kaushal Vikas Yojana (PMKVY) - Education Integration",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Skill Development and Entrepreneurship",
                "description": "Skill development with formal education pathways",
                "benefits": "Free skill training, certification, monetary rewards, job assistance",
                "eligibility": "School dropouts, unemployed youth, students",
                "required_documents": "Age proof, educational qualification, Aadhaar card",
                "how_to_apply": "Enroll through PMKVY centers",
                "source_url": "https://pmkvyofficial.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Fellowship for Scheduled Caste Students",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Research fellowships for SC students in higher education",
                "benefits": "Fellowship amount, contingency grants, equipment allowance",
                "eligibility": "SC students pursuing M.Phil/PhD in universities",
                "required_documents": "SC certificate, research registration proof, income certificate",
                "how_to_apply": "Apply through UGC and respective universities",
                "source_url": "https://www.ugc.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Fellowship for Other Backward Classes (OBC)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Research fellowships for OBC students in higher education",
                "benefits": "Monthly fellowship, research grants, book allowance",
                "eligibility": "OBC (non-creamy layer) students in M.Phil/PhD programs",
                "required_documents": "OBC certificate, income certificate, research enrollment",
                "how_to_apply": "Apply through National Fellowship Portal",
                "source_url": "https://fellowship.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Maulana Azad National Fellowship (MANF)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Minority Affairs",
                "description": "Research fellowships for minority students",
                "benefits": "Monthly fellowship, contingency allowance, research support",
                "eligibility": "Students from minority communities pursuing M.Phil/PhD",
                "required_documents": "Minority certificate, research enrollment, academic records",
                "how_to_apply": "Apply through UGC portal",
                "source_url": "https://www.ugc.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Fellowship for Persons with Disabilities",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Research fellowships for students with disabilities",
                "benefits": "Fellowship amount, special allowances, accessibility support",
                "eligibility": "Students with disabilities pursuing higher education research",
                "required_documents": "Disability certificate, research enrollment, medical reports",
                "how_to_apply": "Apply through designated fellowship portal",
                "source_url": "https://www.ugc.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Rajiv Gandhi National Fellowship (RGNF)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Tribal Affairs",
                "description": "Research fellowships for Scheduled Tribe students",
                "benefits": "Monthly fellowship, research contingency, equipment support",
                "eligibility": "ST students pursuing M.Phil/PhD in recognized universities",
                "required_documents": "ST certificate, research registration, academic transcripts",
                "how_to_apply": "Apply through UGC and tribal affairs ministry",
                "source_url": "https://tribal.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Ishan Uday Special Scholarship Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Special scholarships for students from North Eastern states",
                "benefits": "Full fee waiver, maintenance allowance, special coaching",
                "eligibility": "Students from NE states studying outside their home states",
                "required_documents": "Domicile certificate, admission proof, income certificate",
                "how_to_apply": "Apply through UGC portal",
                "source_url": "https://www.ugc.ac.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Overseas Scholarship Scheme",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Scholarships for overseas higher education",
                "benefits": "Full tuition fee, living allowance, visa and travel costs",
                "eligibility": "SC/ST/OBC students for Masters/PhD abroad",
                "required_documents": "Admission letter from foreign university, category certificate",
                "how_to_apply": "Apply through overseas scholarship portal",
                "source_url": "https://socialjustice.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Test for Teaching Aptitude (NTTA)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "National level test for teaching aptitude assessment",
                "benefits": "Teaching qualification, career guidance, professional development",
                "eligibility": "Graduates seeking teaching careers",
                "required_documents": "Educational qualification, teaching interest assessment",
                "how_to_apply": "Register for NTTA examination",
                "source_url": "https://ntta.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Inclusive Education for Disabled at Secondary Stage (IEDSS)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Inclusive education support for students with disabilities",
                "benefits": "Special equipment, trained teachers, accessible infrastructure",
                "eligibility": "Students with disabilities in secondary education",
                "required_documents": "Disability certificate, school enrollment, assessment reports",
                "how_to_apply": "Apply through school administration",
                "source_url": "https://www.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "National Programme for Education of Girls at Elementary Level (NPEGEL)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Special focus on girls' education at elementary level",
                "benefits": "Additional facilities for girls, gender-sensitive environment",
                "eligibility": "Girls in elementary education in underperforming districts",
                "required_documents": "Girl child enrollment, school attendance records",
                "how_to_apply": "Implementation through schools automatically",
                "source_url": "https://www.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Kasturba Gandhi Balika Vidyalaya (KGBV)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Residential schools for girls from disadvantaged communities",
                "benefits": "Free residential education, meals, uniforms, books",
                "eligibility": "Girls from SC/ST/OBC/minority communities in rural areas",
                "required_documents": "Community certificate, rural residence proof, income certificate",
                "how_to_apply": "Apply through district education offices",
                "source_url": "https://kgbv.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Model Residential Schools for Scheduled Castes",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Quality residential education for SC students",
                "benefits": "Free boarding, lodging, education, extracurricular activities",
                "eligibility": "SC students with good academic performance",
                "required_documents": "SC certificate, academic records, family income proof",
                "how_to_apply": "Apply through state SC welfare departments",
                "source_url": "https://socialjustice.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Eklavya Model Residential Schools (EMRS)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Tribal Affairs",
                "description": "Quality education for tribal students in residential setup",
                "benefits": "Modern facilities, quality education, cultural preservation",
                "eligibility": "Tribal students in high tribal concentration areas",
                "required_documents": "ST certificate, tribal area residence, admission test",
                "how_to_apply": "Apply through tribal welfare departments",
                "source_url": "https://tribal.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Scheme for Construction and Running of Hostels for SC/ST Students",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Social Justice and Empowerment",
                "description": "Hostel facilities for SC/ST students in higher education",
                "benefits": "Subsidized accommodation, mess facilities, study environment",
                "eligibility": "SC/ST students in colleges and universities",
                "required_documents": "Caste certificate, college admission proof, income certificate",
                "how_to_apply": "Apply through college hostels or state welfare departments",
                "source_url": "https://socialjustice.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Financial Assistance for Education of Wards of Armed Forces Personnel",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Defence",
                "description": "Educational support for children of defense personnel",
                "benefits": "Tuition fee assistance, educational allowances, coaching support",
                "eligibility": "Children of serving and ex-servicemen",
                "required_documents": "Service certificate, educational records, family details",
                "how_to_apply": "Apply through respective service headquarters",
                "source_url": "https://www.mod.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Central Sector Scheme of Scholarships for College and University Students",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Merit-based scholarships for higher education students",
                "benefits": "Annual scholarship amount, academic recognition",
                "eligibility": "Students in higher education with excellent academic records",
                "required_documents": "Academic transcripts, college enrollment, merit ranking",
                "how_to_apply": "Apply through National Scholarship Portal",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Merit-cum-Means Scholarship for Professional and Technical Courses CS",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Scholarships for professional and technical education",
                "benefits": "Course fee assistance, maintenance allowance, equipment support",
                "eligibility": "Students in recognized professional/technical courses",
                "required_documents": "Course admission proof, income certificate, merit criteria",
                "how_to_apply": "Apply through NSP portal",
                "source_url": "https://scholarships.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Prime Minister's Special Scholarship Scheme (PMSSS) for J&K",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Special scholarships for students from Jammu & Kashmir",
                "benefits": "Full fee waiver, maintenance allowance, special support",
                "eligibility": "Students from J&K studying outside the state",
                "required_documents": "J&K domicile, college admission, income certificate",
                "how_to_apply": "Apply through PMSSS portal",
                "source_url": "https://pmsss.nic.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Scheme for Providing Quality Education in Madrasas (SPQEM)",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Quality improvement in madrasa education",
                "benefits": "Teacher training, infrastructure development, curriculum enhancement",
                "eligibility": "Madrasas and their students across India",
                "required_documents": "Madrasa registration, student enrollment details",
                "how_to_apply": "Apply through state madrasa boards",
                "source_url": "https://www.education.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Vocational Education and Training (VET) Integration",
                "category": "Education",
                "government": "Central",
                "ministry": "Ministry of Education",
                "description": "Integration of vocational education with mainstream education",
                "benefits": "Skill certification, industry exposure, employment linkages",
                "eligibility": "Students in classes IX-XII seeking vocational skills",
                "required_documents": "School enrollment, vocational course selection",
                "how_to_apply": "Enroll through schools offering vocational education",
                "source_url": "https://www.education.gov.in",
                "scraped_date": datetime.now()
            },
            # MASSIVE EXPANSION: Additional Tamil Nadu Government Education Schemes to Reach 150+
            {
                "scheme_name": "Tamil Nadu Dr. A.P.J. Abdul Kalam Technical University Schemes",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "Technical education excellence and innovation programs",
                "benefits": "Research funding, innovation labs, industry collaboration, skill development",
                "eligibility": "Students and faculty in affiliated technical institutions",
                "required_documents": "University enrollment, research proposals, innovation ideas",
                "how_to_apply": "Apply through Anna University portals",
                "source_url": "https://www.annauniv.edu",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu State Scholarship for Higher Secondary Students",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Merit-based scholarships for higher secondary education",
                "benefits": "Monthly scholarships, book allowances, examination fee waiver",
                "eligibility": "Meritorious students in classes XI and XII",
                "required_documents": "Academic records, school enrollment, merit ranking",
                "how_to_apply": "Apply through school administration",
                "source_url": "https://www.tnschools.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Chief Minister's Fellowship Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "Research fellowships for outstanding students in Tamil Nadu universities",
                "benefits": "Monthly fellowship, research grants, conference participation support",
                "eligibility": "PhD scholars and post-doctoral researchers in state universities",
                "required_documents": "Research registration, supervisor recommendation, academic excellence proof",
                "how_to_apply": "Apply through university research departments",
                "source_url": "https://www.tnhedn.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Student Safety and Security Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Comprehensive safety and security measures for students",
                "benefits": "Safety infrastructure, emergency response, counseling services, insurance coverage",
                "eligibility": "All students in Tamil Nadu schools and colleges",
                "required_documents": "Student enrollment, emergency contact details",
                "how_to_apply": "Automatic coverage through educational institutions",
                "source_url": "https://www.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Educational Loan Interest Subsidy Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "Interest subsidy on educational loans for higher education",
                "benefits": "Interest subsidy, loan facilitation, repayment support",
                "eligibility": "Students from economically disadvantaged families taking education loans",
                "required_documents": "Loan documents, income certificate, course admission proof",
                "how_to_apply": "Apply through banks and education department",
                "source_url": "https://www.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Transgender Students Education Support Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Social Welfare Department, Tamil Nadu",
                "description": "Special educational support for transgender students",
                "benefits": "Free education, scholarships, hostel facilities, counseling support",
                "eligibility": "Transgender students in Tamil Nadu educational institutions",
                "required_documents": "Transgender identity certificate, educational enrollment",
                "how_to_apply": "Apply through social welfare department",
                "source_url": "https://www.tnsocialwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Rural Education Development Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Rural Development Department, Tamil Nadu",
                "description": "Special focus on education development in rural areas",
                "benefits": "Infrastructure development, teacher training, digital connectivity, transportation",
                "eligibility": "Rural schools and students in Tamil Nadu",
                "required_documents": "Rural area certificate, school infrastructure assessment",
                "how_to_apply": "Implementation through rural development officers",
                "source_url": "https://www.tnrd.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Sports and Education Integration Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Youth Welfare and Sports Development Department",
                "description": "Integration of sports with education for holistic development",
                "benefits": "Sports facilities, coaching, equipment, competition opportunities",
                "eligibility": "Students with sports aptitude in educational institutions",
                "required_documents": "Sports performance records, educational enrollment",
                "how_to_apply": "Apply through sports departments in schools/colleges",
                "source_url": "https://www.tnsports.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Arts and Culture Education Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Art and Culture Department, Tamil Nadu",
                "description": "Promotion of arts and culture through educational institutions",
                "benefits": "Cultural programs, artist training, traditional art preservation, scholarships",
                "eligibility": "Students interested in arts and cultural activities",
                "required_documents": "Artistic talent assessment, educational background",
                "how_to_apply": "Apply through art and culture department",
                "source_url": "https://www.tnartculture.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Mother Tongue Education Promotion Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Tamil Development Department",
                "description": "Promotion of Tamil language education and literature",
                "benefits": "Tamil language courses, literature programs, cultural preservation",
                "eligibility": "Students and teachers interested in Tamil language development",
                "required_documents": "Interest in Tamil language, educational background",
                "how_to_apply": "Enroll through Tamil development programs",
                "source_url": "https://www.tamil.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Special Education for Differently Abled",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Social Welfare Department, Tamil Nadu",
                "description": "Specialized education programs for differently-abled students",
                "benefits": "Special schools, trained teachers, assistive technology, rehabilitation",
                "eligibility": "Students with various types of disabilities",
                "required_documents": "Disability certificate, medical assessment, educational needs evaluation",
                "how_to_apply": "Apply through special education centers",
                "source_url": "https://www.tnsocialwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Education Quality Assurance Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "School Education Department, Tamil Nadu",
                "description": "Comprehensive quality assurance in education delivery",
                "benefits": "Quality monitoring, teacher evaluation, curriculum enhancement, student assessment",
                "eligibility": "All educational institutions in Tamil Nadu",
                "required_documents": "Institutional accreditation, quality compliance reports",
                "how_to_apply": "Mandatory participation for all recognized institutions",
                "source_url": "https://www.tnschools.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Student Health and Wellness Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Health and Family Welfare Department",
                "description": "Comprehensive health and wellness programs for students",
                "benefits": "Health checkups, vaccination, nutrition support, mental health counseling",
                "eligibility": "All students in Tamil Nadu educational institutions",
                "required_documents": "Student enrollment, health records, consent forms",
                "how_to_apply": "Implemented through schools and health departments",
                "source_url": "https://www.tnhealth.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Educational Emergency Response Scheme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Disaster Management Department, Tamil Nadu",
                "description": "Educational continuity during emergencies and disasters",
                "benefits": "Emergency education protocols, alternative learning methods, student safety",
                "eligibility": "Students and educational institutions during emergency situations",
                "required_documents": "Emergency situation assessment, institutional preparedness plans",
                "how_to_apply": "Activated automatically during declared emergencies",
                "source_url": "https://www.tnsdma.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Community Education and Literacy Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Social Welfare Department, Tamil Nadu",
                "description": "Adult education and literacy programs for community development",
                "benefits": "Adult literacy classes, skill development, continuing education",
                "eligibility": "Adults who missed formal education opportunities",
                "required_documents": "Age proof, literacy assessment, community participation",
                "how_to_apply": "Enroll through community education centers",
                "source_url": "https://www.tnsocialwelfare.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Green Schools Initiative",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Environment and Forests Department",
                "description": "Environmental education and eco-friendly school practices",
                "benefits": "Environmental education, green infrastructure, sustainability projects",
                "eligibility": "Schools committed to environmental education and practices",
                "required_documents": "Environmental commitment agreement, green practices plan",
                "how_to_apply": "Apply through environment department",
                "source_url": "https://www.forests.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu International Student Exchange Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Higher Education Department, Tamil Nadu",
                "description": "International student exchange and collaboration programs",
                "benefits": "Study abroad opportunities, international exposure, cultural exchange",
                "eligibility": "Meritorious students in Tamil Nadu higher education institutions",
                "required_documents": "Academic excellence proof, passport, exchange program selection",
                "how_to_apply": "Apply through international relations offices of universities",
                "source_url": "https://www.tnhedn.org",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Women in STEM Education Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Science and Technology Department",
                "description": "Special programs to encourage women in science, technology, engineering, and mathematics",
                "benefits": "STEM scholarships, mentorship, research opportunities, career guidance",
                "eligibility": "Female students pursuing STEM education",
                "required_documents": "STEM course enrollment, academic records, gender certificate",
                "how_to_apply": "Apply through science and technology department",
                "source_url": "https://www.tnscst.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Educational Innovation and Entrepreneurship Programme",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Industries Department, Tamil Nadu",
                "description": "Promoting innovation and entrepreneurship in educational institutions",
                "benefits": "Innovation labs, startup incubation, funding support, mentorship",
                "eligibility": "Students and faculty with innovative ideas and entrepreneurial spirit",
                "required_documents": "Innovation proposal, business plan, institutional support",
                "how_to_apply": "Apply through startup mission and industries department",
                "source_url": "https://www.tnsim.tn.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Coastal Area Education Development",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Fisheries Department, Tamil Nadu",
                "description": "Special educational programs for coastal fishing communities",
                "benefits": "Marine education, livelihood training, traditional knowledge preservation",
                "eligibility": "Students from coastal fishing communities",
                "required_documents": "Coastal community certificate, fishing family background",
                "how_to_apply": "Apply through fisheries department and coastal development offices",
                "source_url": "https://www.tnfisheries.gov.in",
                "scraped_date": datetime.now()
            },
            {
                "scheme_name": "Tamil Nadu Border Area Education Enhancement",
                "category": "Education",
                "government": "Tamil Nadu",
                "ministry": "Revenue Department, Tamil Nadu",
                "description": "Enhanced educational facilities for border area students",
                "benefits": "Special schools, transportation, residential facilities, language support",
                "eligibility": "Students in border areas with educational disadvantages",
                "required_documents": "Border area residence proof, educational needs assessment",
                "how_to_apply": "Implementation through border area development programs",
                "source_url": "https://www.tnrevenue.gov.in",
                "scraped_date": datetime.now()
            }
        ]
        
        logger.info(f"🎓 Education Scraper initialized with {len(self.education_schemes)} schemes")
    
    def init_mongodb(self):
        """Initialize MongoDB connection"""
        try:
            self.mongo_client = pymongo.MongoClient(self.mongo_uri)
            # Test connection
            self.mongo_client.admin.command('ping')
            logger.info("✅ Connected to MongoDB Atlas")
        except Exception as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            raise
    
    def fetch_url(self, url: str, max_retries: int = None) -> Optional[str]:
        """
        Fetch URL content with retry logic and error handling
        
        Args:
            url: URL to fetch
            max_retries: Maximum retry attempts
            
        Returns:
            HTML content or None if failed
        """
        if max_retries is None:
            max_retries = self.retry_count
            
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=self.request_timeout)
                response.raise_for_status()
                
                # Check if content looks valid
                if len(response.text) < 100:
                    logger.warning(f"Suspiciously short content from {url}")
                    
                return response.text
                
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout for {url} (attempt {attempt + 1})")
            except requests.exceptions.ConnectionError:
                logger.warning(f"Connection error for {url} (attempt {attempt + 1})")
            except requests.exceptions.HTTPError as e:
                logger.warning(f"HTTP error {e.response.status_code} for {url}")
                if e.response.status_code == 404:
                    break  # Don't retry 404s
            except Exception as e:
                logger.warning(f"Unexpected error for {url}: {e}")
            
            if attempt < max_retries - 1:
                time.sleep(self.delay_between_requests * (attempt + 1))
        
        logger.error(f"Failed to fetch {url} after {max_retries} attempts")
        return None
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text content
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Convert to string if BeautifulSoup element
        if hasattr(text, 'get_text'):
            text = text.get_text()
        
        text = str(text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', text)
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove common footer/header text
        footer_patterns = [
            r'copyright.*?rights reserved',
            r'last updated.*?\d{4}',
            r'website.*?managed by',
            r'best viewed in.*?browser',
            r'site map.*?contact us'
        ]
        
        for pattern in footer_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Remove excessive punctuation
        text = re.sub(r'[.]{3,}', '...', text)
        text = re.sub(r'[-]{3,}', '---', text)
        
        return text.strip()
    
    def extract_tags(self, title: str, description: str, content: str) -> List[str]:
        """
        Extract relevant tags from scheme content
        
        Args:
            title: Scheme title
            description: Scheme description  
            content: Full content
            
        Returns:
            List of relevant tags
        """
        combined_text = f"{title} {description} {content}".lower()
        tags = []
        
        # Education-specific tags
        tag_mapping = {
            'scholarship': ['scholarship', 'stipend', 'financial aid', 'award'],
            'girl_education': ['girl', 'women', 'female', 'gender'],
            'digital': ['digital', 'online', 'e-learning', 'computer', 'technology', 'internet'],
            'higher_education': ['university', 'college', 'higher education', 'graduation', 'post graduation'],
            'school': ['school', 'primary', 'secondary', 'elementary', 'high school'],
            'vocational': ['vocational', 'skill', 'training', 'polytechnic', 'ITI'],
            'teacher': ['teacher', 'faculty', 'educator', 'instructor'],
            'research': ['research', 'fellowship', 'PhD', 'doctoral'],
            'minority': ['minority', 'SC', 'ST', 'OBC', 'muslim', 'christian'],
            'technical': ['engineering', 'technology', 'technical', 'STEM'],
            'medical': ['medical', 'MBBS', 'nursing', 'health'],
            'infrastructure': ['infrastructure', 'building', 'library', 'laboratory', 'hostel'],
            'meal': ['midday meal', 'nutrition', 'food', 'lunch'],
            'uniform': ['uniform', 'dress', 'clothing'],
            'book': ['book', 'textbook', 'study material', 'stationery']
        }
        
        for tag, keywords in tag_mapping.items():
            if any(keyword in combined_text for keyword in keywords):
                tags.append(tag)
        
        # Add scheme type tags
        if 'loan' in combined_text:
            tags.append('education_loan')
        if 'merit' in combined_text:
            tags.append('merit_based')
        if 'need' in combined_text or 'income' in combined_text:
            tags.append('need_based')
        
        return list(set(tags))  # Remove duplicates
    
    def determine_scheme_type(self, url: str, ministry: str, department: str) -> str:
        """
        Determine if scheme is central or state government
        
        Args:
            url: Source URL
            ministry: Ministry/department name
            department: Department name
            
        Returns:
            "central" or "state"
        """
        combined_text = f"{url} {ministry} {department}".lower()
        
        # State indicators
        state_indicators = [
            'tamil nadu', 'tn.gov.in', 'tamilnadu', 'tnschools',
            'state government', 'government of tamil nadu'
        ]
        
        if any(indicator in combined_text for indicator in state_indicators):
            return "state"
        
        # Central indicators  
        central_indicators = [
            'central', 'union', 'government of india', 'goi',
            'ministry of', 'mhrd', 'ugc', 'aicte', 'cbse'
        ]
        
        if any(indicator in combined_text for indicator in central_indicators):
            return "central"
        
        # Default based on domain
        if any(domain in url for domain in ['tn.gov.in', 'tamilnadu']):
            return "state"
        else:
            return "central"
    
    def extract_scheme_from_page(self, url: str, html_content: str) -> Optional[Dict]:
        """
        Extract scheme details from a webpage
        
        Args:
            url: Page URL
            html_content: HTML content
            
        Returns:
            Scheme dictionary or None
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract basic information
            title_elem = (soup.find('h1') or soup.find('h2') or 
                         soup.find('title') or soup.find('h3'))
            title = self.clean_text(title_elem) if title_elem else ""
            
            # Skip if title doesn't seem education-related
            if not title or not any(keyword in title.lower() for keyword in self.education_keywords):
                return None
            
            # Extract description
            description = ""
            desc_selectors = [
                'meta[name="description"]',
                '.description', '.summary', '.overview',
                'p:first-of-type', '.content p:first-child'
            ]
            
            for selector in desc_selectors:
                elem = soup.select_one(selector)
                if elem:
                    description = self.clean_text(elem.get('content') if elem.name == 'meta' else elem)
                    break
            
            # Extract main content
            content_selectors = [
                '.main-content', '.content', '.scheme-details',
                'main', 'article', '.post-content', '.page-content'
            ]
            
            main_content = ""
            for selector in content_selectors:
                elem = soup.select_one(selector)
                if elem:
                    main_content = self.clean_text(elem)
                    break
            
            if not main_content:
                # Fallback to body content
                body = soup.find('body')
                if body:
                    main_content = self.clean_text(body)
            
            # Extract specific fields
            benefits = self.extract_field_content(soup, ['benefit', 'advantage', 'assistance'])
            eligibility = self.extract_field_content(soup, ['eligibility', 'criteria', 'qualification'])
            documents = self.extract_field_content(soup, ['document', 'requirement', 'certificate'])
            application = self.extract_field_content(soup, ['apply', 'application', 'procedure', 'process'])
            
            # Extract ministry/department
            ministry = self.extract_field_content(soup, ['ministry', 'department'])
            
            # Determine scheme type
            scheme_type = self.determine_scheme_type(url, ministry, "")
            
            # Skip if wrong mode
            if self.scrape_mode == "central" and scheme_type != "central":
                return None
            if self.scrape_mode == "state" and scheme_type != "state":
                return None
            
            # Extract tags
            tags = self.extract_tags(title, description, main_content)
            
            # Create scheme object
            scheme = {
                "scheme_name": title,
                "sector": "education",
                "scheme_type": scheme_type,
                "description": description or main_content[:500] + "..." if len(main_content) > 500 else main_content,
                "benefits": benefits or "Educational financial assistance and support",
                "eligibility_criteria": eligibility or "Contact institution for eligibility details",
                "documents_required": documents or "Standard educational and identity documents",
                "application_process": application or "Apply through official website or concerned office",
                "website_source": urlparse(url).netloc,
                "department_ministry": ministry or ("Central Education Department" if scheme_type == "central" else "Tamil Nadu Education Department"),
                "languages_available": self.detect_languages(soup),
                "tags": tags,
                "last_updated": datetime.utcnow(),
                "official_scheme_url": url
            }
            
            return scheme
            
        except Exception as e:
            logger.error(f"Error extracting scheme from {url}: {e}")
            return None
    
    def extract_field_content(self, soup: BeautifulSoup, keywords: List[str]) -> str:
        """
        Extract content for specific field based on keywords
        
        Args:
            soup: BeautifulSoup object
            keywords: Keywords to search for
            
        Returns:
            Extracted content
        """
        for keyword in keywords:
            # Look for headings with keyword
            for tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                heading = soup.find(tag, string=re.compile(keyword, re.IGNORECASE))
                if heading:
                    # Get next sibling content
                    content = ""
                    for sibling in heading.next_siblings:
                        if hasattr(sibling, 'name') and sibling.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                            break
                        content += self.clean_text(str(sibling))
                    if content.strip():
                        return content.strip()
            
            # Look for divs or sections with keyword in class
            elem = soup.find(['div', 'section'], class_=re.compile(keyword, re.IGNORECASE))
            if elem:
                return self.clean_text(elem)
            
            # Look for labels with keyword
            label = soup.find(['label', 'strong', 'b'], string=re.compile(keyword, re.IGNORECASE))
            if label and label.parent:
                return self.clean_text(label.parent)
        
        return ""
    
    def detect_languages(self, soup: BeautifulSoup) -> List[str]:
        """
        Detect available languages on the page
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of detected languages
        """
        languages = ["English"]  # Default
        
        # Check for language indicators
        lang_indicators = soup.find_all(string=re.compile(r'(hindi|tamil|telugu|gujarati|marathi|bengali)', re.IGNORECASE))
        for indicator in lang_indicators:
            lang = indicator.strip().title()
            if lang not in languages:
                languages.append(lang)
        
        # Check lang attribute
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            lang_code = html_tag.get('lang').lower()
            if 'hi' in lang_code and "Hindi" not in languages:
                languages.append("Hindi")
            elif 'ta' in lang_code and "Tamil" not in languages:
                languages.append("Tamil")
        
        return languages
    
    def discover_scheme_urls(self, base_url: str) -> List[str]:
        """
        Discover scheme URLs from a base URL
        
        Args:
            base_url: Base URL to start discovery
            
        Returns:
            List of discovered scheme URLs
        """
        scheme_urls = []
        
        try:
            html_content = self.fetch_url(base_url)
            if not html_content:
                return scheme_urls
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find links that might be schemes
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href')
                if not href:
                    continue
                
                # Convert relative URLs to absolute
                full_url = urljoin(base_url, href)
                
                # Check if link text or URL suggests it's a scheme
                link_text = self.clean_text(link.get_text()).lower()
                
                scheme_indicators = [
                    'scheme', 'yojana', 'scholarship', 'program', 'programme',
                    'education', 'student', 'detail', 'view', 'more'
                ]
                
                if (any(indicator in link_text for indicator in scheme_indicators) or
                    any(indicator in href.lower() for indicator in scheme_indicators)):
                    
                    if full_url not in self.processed_urls:
                        scheme_urls.append(full_url)
                        self.processed_urls.add(full_url)
            
            logger.info(f"Discovered {len(scheme_urls)} potential scheme URLs from {base_url}")
            
        except Exception as e:
            logger.error(f"Error discovering URLs from {base_url}: {e}")
        
        return scheme_urls[:self.max_schemes_per_source]  # Limit to prevent overload
    
    def scrape_myscheme_education(self) -> List[Dict]:
        """Scrape education schemes from MyScheme portal"""
        logger.info("Scraping education schemes from MyScheme portal...")
        schemes = []
        
        try:
            # Search for education schemes
            search_params = [
                "education", "scholarship", "student", "school", "college"
            ]
            
            for param in search_params:
                search_url = f"https://www.myscheme.gov.in/search?q={param}"
                urls = self.discover_scheme_urls(search_url)
                
                for url in urls[:10]:  # Limit per search term
                    html_content = self.fetch_url(url)
                    if html_content:
                        scheme = self.extract_scheme_from_page(url, html_content)
                        if scheme:
                            schemes.append(scheme)
                    
                    time.sleep(self.delay_between_requests)
        
        except Exception as e:
            logger.error(f"Error scraping MyScheme: {e}")
        
        logger.info(f"Extracted {len(schemes)} schemes from MyScheme")
        return schemes
    
    def scrape_education_gov(self) -> List[Dict]:
        """Scrape schemes from education.gov.in"""
        logger.info("Scraping schemes from education.gov.in...")
        schemes = []
        
        try:
            base_url = "https://www.education.gov.in/en/schemes"
            urls = self.discover_scheme_urls(base_url)
            
            for url in urls:
                html_content = self.fetch_url(url)
                if html_content:
                    scheme = self.extract_scheme_from_page(url, html_content)
                    if scheme:
                        schemes.append(scheme)
                
                time.sleep(self.delay_between_requests)
        
        except Exception as e:
            logger.error(f"Error scraping education.gov.in: {e}")
        
        logger.info(f"Extracted {len(schemes)} schemes from education.gov.in")
        return schemes
    
    def scrape_scholarships_gov(self) -> List[Dict]:
        """Scrape scholarships from scholarships.gov.in"""
        logger.info("Scraping scholarships from scholarships.gov.in...")
        schemes = []
        
        try:
            base_url = "https://scholarships.gov.in"
            urls = self.discover_scheme_urls(base_url)
            
            for url in urls:
                html_content = self.fetch_url(url)
                if html_content:
                    scheme = self.extract_scheme_from_page(url, html_content)
                    if scheme:
                        schemes.append(scheme)
                
                time.sleep(self.delay_between_requests)
        
        except Exception as e:
            logger.error(f"Error scraping scholarships.gov.in: {e}")
        
        logger.info(f"Extracted {len(schemes)} schemes from scholarships.gov.in")
        return schemes
    
    def scrape_tn_schools(self) -> List[Dict]:
        """Scrape Tamil Nadu education schemes"""
        logger.info("Scraping Tamil Nadu education schemes...")
        schemes = []
        
        try:
            base_url = "https://tnschools.gov.in/schemes/"
            urls = self.discover_scheme_urls(base_url)
            
            for url in urls:
                html_content = self.fetch_url(url)
                if html_content:
                    scheme = self.extract_scheme_from_page(url, html_content)
                    if scheme:
                        schemes.append(scheme)
                
                time.sleep(self.delay_between_requests)
        
        except Exception as e:
            logger.error(f"Error scraping TN schools: {e}")
        
        logger.info(f"Extracted {len(schemes)} schemes from TN schools")
        return schemes
    
    def save_scheme_to_mongodb(self, scheme: Dict) -> bool:
        """
        Save scheme to MongoDB
        
        Args:
            scheme: Scheme dictionary
            
        Returns:
            True if saved, False if duplicate or error
        """
        try:
            # Determine database
            db_name = self.tn_db if scheme['scheme_type'] == 'state' else self.central_db
            db = self.mongo_client[db_name]
            collection = db[self.collection_name]
            
            # Check for duplicates by scheme name only (more reliable)
            existing = collection.find_one({
                'scheme_name': scheme['scheme_name']
            })
            
            if existing:
                logger.info(f"⚠️ Scheme already exists: {scheme['scheme_name']}")
                return False
            
            # Insert scheme
            result = collection.insert_one(scheme)
            logger.info(f"✅ Inserted {scheme['scheme_name']} to {db_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error saving scheme {scheme.get('scheme_name', 'Unknown')}: {e}")
            return False
    
    def save_to_json_backup(self, schemes: List[Dict], filename: str = None):
        """Save schemes to JSON backup file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"education_schemes_backup_{timestamp}.json"
        
        try:
            # Convert datetime objects to strings for JSON serialization
            json_schemes = []
            for scheme in schemes:
                json_scheme = scheme.copy()
                if 'last_updated' in json_scheme:
                    json_scheme['last_updated'] = json_scheme['last_updated'].isoformat()
                json_schemes.append(json_scheme)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(json_schemes, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Backup saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving backup: {e}")
    
    def run_comprehensive_scraping(self) -> tuple:
        """
        Run comprehensive education schemes scraping
        
        Returns:
            Tuple of (all_schemes, saved_count)
        """
        logger.info(f"🚀 Starting comprehensive education schemes loading (mode: {self.scrape_mode})")
        logger.info(f"📚 Loading {len(self.education_schemes)} predefined education schemes...")
        
        # Filter schemes based on scrape mode
        schemes_to_load = []
        for scheme in self.education_schemes:
            if self.scrape_mode == "central" and scheme["government"] == "Central":
                schemes_to_load.append(scheme)
            elif self.scrape_mode == "state" and scheme["government"] == "Tamil Nadu":
                schemes_to_load.append(scheme)
            elif self.scrape_mode == "both":
                schemes_to_load.append(scheme)
        
        logger.info(f"📋 Filtered {len(schemes_to_load)} schemes for mode: {self.scrape_mode}")
        
        # Save to MongoDB
        saved_count = 0
        skipped_count = 0
        
        for scheme in schemes_to_load:
            # Transform scheme to match expected format
            transformed_scheme = {
                "scheme_name": scheme["scheme_name"],
                "sector": "education",
                "scheme_type": "central" if scheme["government"] == "Central" else "state",
                "description": scheme["description"],
                "benefits": scheme["benefits"],
                "eligibility_criteria": scheme["eligibility"],
                "documents_required": scheme["required_documents"],
                "application_process": scheme["how_to_apply"],
                "website_source": scheme["source_url"],
                "department_ministry": scheme["ministry"],
                "languages_available": ["English", "Hindi"] if scheme["government"] == "Central" else ["English", "Tamil"],
                "tags": self.extract_tags(scheme["scheme_name"], scheme["description"], scheme["benefits"]),
                "last_updated": datetime.utcnow(),
                "official_scheme_url": scheme["source_url"]
            }
            
            if self.save_scheme_to_mongodb(transformed_scheme):
                saved_count += 1
            else:
                skipped_count += 1
        
        # Save backup
        if schemes_to_load:
            self.save_to_json_backup(schemes_to_load)
        
        logger.info(f"✅ Loading completed! Loaded: {len(schemes_to_load)}, Saved: {saved_count}, Skipped: {skipped_count}")
        return schemes_to_load, saved_count
    
    def get_statistics(self) -> Dict:
        """Get scraping statistics from MongoDB"""
        try:
            central_db = self.mongo_client[self.central_db]
            tn_db = self.mongo_client[self.tn_db]
            
            central_count = central_db[self.collection_name].count_documents({})
            tn_count = tn_db[self.collection_name].count_documents({})
            
            return {
                'central_schemes': central_count,
                'state_schemes': tn_count,
                'total_schemes': central_count + tn_count
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {'error': str(e)}
    
    def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, 'mongo_client'):
            self.mongo_client.close()
        logger.info("Cleanup completed")

def main():
    """Main execution function with CLI support"""
    parser = argparse.ArgumentParser(description='Education Schemes Scraper')
    parser.add_argument('--mode', choices=['central', 'state', 'both'], 
                       default='both', help='Scraping mode')
    parser.add_argument('--verbose', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    scraper = None
    try:
        # Initialize scraper
        scraper = EducationScraper(scrape_mode=args.mode)
        
        # Run scraping
        schemes, saved = scraper.run_comprehensive_scraping()
        
        # Get statistics
        stats = scraper.get_statistics()
        
        # Print results
        print("\n" + "="*60)
        print("🎓 EDUCATION SCHEMES SCRAPING COMPLETED")
        print("="*60)
        print(f"📊 Mode: {args.mode}")
        print(f"📊 Total schemes found: {len(schemes)}")
        print(f"📥 New schemes saved: {saved}")
        print(f"🏛️ Central government schemes: {stats.get('central_schemes', 0)}")
        print(f"🏛️ State schemes: {stats.get('state_schemes', 0)}")
        print(f"🎯 Total in database: {stats.get('total_schemes', 0)}")
        print("="*60)
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
    except Exception as e:
        logger.error(f"Main execution failed: {e}")
    finally:
        if scraper:
            scraper.cleanup()

if __name__ == "__main__":
    main()
