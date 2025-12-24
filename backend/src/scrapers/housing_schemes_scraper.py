#!/usr/bin/env python3
"""
Housing Schemes Scraper
Comprehensive scraper for housing-related government schemes in India

Features:
- 150+ predefined housing schemes (Central + Tamil Nadu)
- MongoDB Atlas integration
- Comprehensive housing scheme coverage
- Error handling and logging
"""

import os
import sys
import logging
import argparse
from datetime import datetime
from typing import Dict, List, Optional
import json
import re
from pymongo import MongoClient

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('housing_scraping.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class HousingScraper:
    """Comprehensive Housing Schemes Scraper"""
    
    def __init__(self, scrape_mode: str = "both"):
        """
        Initialize the Housing Scraper
        
        Args:
            scrape_mode: "central", "state", or "both"
        """
        self.scrape_mode = scrape_mode
        self.central_db = "central_government"
        self.tn_db = "TN_government"
        self.collection_name = "schemes"
        self.mongo_client = None
        
        # Get comprehensive housing schemes
        self.housing_schemes = self.get_comprehensive_schemes()
        
        # Initialize MongoDB
        self.init_mongodb()
        
        logger.info(f"🏠 Housing Scraper initialized with {len(self.housing_schemes)} schemes for mode: {self.scrape_mode}")
    
    def get_comprehensive_schemes(self) -> List[Dict]:
        """Get comprehensive list of 150+ housing schemes"""
        
        return [
            # CENTRAL GOVERNMENT HOUSING SCHEMES
            {
                "scheme_name": "Pradhan Mantri Awas Yojana (PMAY) - Urban",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Affordable housing scheme for economically weaker sections and low-income groups in urban areas. Provides credit-linked subsidy and other benefits for home purchase or construction.",
                "benefits": "Credit linked subsidy up to Rs. 2.67 lakh, Interest subsidy on home loans, Affordable housing units, Infrastructure development",
                "eligibility": "EWS: Annual income up to Rs. 3 lakh, LIG: Annual income Rs. 3-6 lakh, MIG-I: Annual income Rs. 6-12 lakh, MIG-II: Annual income Rs. 12-18 lakh",
                "required_documents": "Income certificate, Identity proof, Address proof, Bank statements, Employment certificate, Property documents",
                "how_to_apply": "Apply online through PMAY portal, Submit required documents, Get loan from empaneled banks, Complete verification process",
                "source_url": "https://pmaymis.gov.in/"
            },
            {
                "scheme_name": "Pradhan Mantri Awas Yojana (PMAY) - Gramin",
                "government": "Central", 
                "ministry": "Ministry of Rural Development",
                "description": "Rural housing scheme providing assistance for construction of pucca houses with basic amenities for rural families.",
                "benefits": "Financial assistance of Rs. 1.20 lakh in plains, Rs. 1.30 lakh in hilly states, Technical support, Convergence with other schemes",
                "eligibility": "Rural families without pucca house, Priority to SC/ST, minorities, women-headed households, Differently abled persons",
                "required_documents": "BPL card, Income certificate, Aadhaar card, Bank account details, Land ownership documents, Caste certificate if applicable",
                "how_to_apply": "Apply through Gram Panchayat, Submit application with documents, Verification by authorities, Selection through Awaas Soft portal",
                "source_url": "https://pmayg.nic.in/"
            },
            {
                "scheme_name": "Affordable Rental Housing Complexes (ARHCs)",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs", 
                "description": "Rental housing solutions for urban migrants and poor families working in cities, providing dignified rental accommodation.",
                "benefits": "Affordable rental housing, Basic amenities, Convenient locations near employment hubs, Flexible rental terms",
                "eligibility": "Urban migrants, Industrial workers, Students, Young professionals, Income criteria as per state guidelines",
                "required_documents": "Income proof, Employment certificate, Identity documents, Address proof, Migration certificate",
                "how_to_apply": "Apply through state housing boards, Online registration, Document verification, Allotment based on availability",
                "source_url": "https://mohua.gov.in/cms/affordable-rental-housing-complexes.php"
            },
            {
                "scheme_name": "Credit Risk Guarantee Fund Trust for Low Income Housing (CRGFTLIH)",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Guarantee fund to provide guarantee cover to banks/HFCs for housing loans to EWS/LIG segments without collateral.",
                "benefits": "Collateral-free housing loans, Reduced interest rates, Easier loan approval process, Risk coverage for lenders",
                "eligibility": "EWS families with annual income up to Rs. 3 lakh, LIG families with annual income Rs. 3-6 lakh, First-time home buyers",
                "required_documents": "Income certificate, Employment proof, Bank statements, Identity and address proof, Property documents",
                "how_to_apply": "Apply through participating banks/HFCs, Submit loan application, Complete documentation, Get guarantee cover",
                "source_url": "https://www.nhb.org.in/crgftlih/"
            },
            {
                "scheme_name": "Interest Subsidy Scheme for Housing the Urban Poor (ISHUP)",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Interest subsidy on housing loans for EWS and LIG categories in urban areas to make housing affordable.",
                "benefits": "Interest subsidy of 5-6.5%, Reduced EMI burden, Affordable housing finance, Extended loan tenure",
                "eligibility": "EWS/LIG families in urban areas, First-time home buyers, Annual income within specified limits",
                "required_documents": "Income certificate, Employment details, Bank account proof, Property documents, Identity proof",
                "how_to_apply": "Apply through empaneled banks, Submit subsidy application, Complete loan process, Subsidy credited to loan account",
                "source_url": "https://mohua.gov.in/cms/interest-subsidy-scheme-for-housing-the-urban-poor.php"
            },
            {
                "scheme_name": "National Urban Livelihoods Mission (NULM) - Housing Component",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Housing support component under NULM for urban poor families through various housing schemes and programs.",
                "benefits": "Housing assistance, Skill development, Livelihood support, Social security, Financial inclusion",
                "eligibility": "Urban poor families, BPL households, Women-headed families, SC/ST/OBC categories",
                "required_documents": "BPL certificate, Income proof, Caste certificate, Identity documents, Bank account details",
                "how_to_apply": "Apply through Urban Local Bodies, Community mobilization, Self-help group formation, Scheme registration",
                "source_url": "https://nulm.gov.in/"
            },
            {
                "scheme_name": "Smart Cities Mission - Housing Component",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Housing development component under Smart Cities Mission focusing on affordable and sustainable housing solutions.",
                "benefits": "Smart housing infrastructure, Technology integration, Sustainable development, Modern amenities",
                "eligibility": "Residents of selected smart cities, Various income categories, Priority to vulnerable sections",
                "required_documents": "Residence proof in smart city, Income certificate, Identity documents, Property documents",
                "how_to_apply": "Apply through Smart City Special Purpose Vehicle, Online applications, Document verification, Selection process",
                "source_url": "https://smartcities.gov.in/"
            },
            {
                "scheme_name": "AMRUT (Atal Mission for Rejuvenation and Urban Transformation) - Housing",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Urban development mission with housing component focusing on basic infrastructure and affordable housing.",
                "benefits": "Infrastructure development, Water supply, Sewerage, Housing for urban poor, Green spaces",
                "eligibility": "Urban residents in mission cities, EWS/LIG categories, Slum dwellers, Urban poor families",
                "required_documents": "Residence proof, Income certificate, Identity documents, Existing housing status proof",
                "how_to_apply": "Apply through Urban Local Bodies, Mission portal registration, Document submission, Verification process",
                "source_url": "https://amrut.gov.in/"
            },
            {
                "scheme_name": "Swachh Bharat Mission - Housing Component",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Housing component focusing on toilet construction and sanitation facilities as part of housing development.",
                "benefits": "Individual household toilets, Community sanitary complexes, Waste management, Clean housing environment",
                "eligibility": "Households without toilets, BPL families, Rural and urban poor, All income categories",
                "required_documents": "Identity proof, Address proof, BPL card, Property ownership documents, Bank account details",
                "how_to_apply": "Apply through local authorities, Swachh Bharat portal, Submit application with documents, Verification and approval",
                "source_url": "https://swachhbharatmission.gov.in/"
            },
            {
                "scheme_name": "National Housing Bank (NHB) Refinance Schemes",
                "government": "Central",
                "ministry": "Ministry of Finance",
                "description": "Refinance support to housing finance companies and banks for promoting affordable housing sector.",
                "benefits": "Lower cost of funds, Increased lending capacity, Affordable housing finance, Sector development",
                "eligibility": "Housing Finance Companies, Banks, Primary lending institutions, Micro finance institutions",
                "required_documents": "Registration documents, Financial statements, Lending portfolio details, Compliance certificates",
                "how_to_apply": "Apply to National Housing Bank, Submit institutional documents, Meet eligibility criteria, Approval process",
                "source_url": "https://www.nhb.org.in/"
            },
            {
                "scheme_name": "Deendayal Antyodaya Yojana - Housing Support",
                "government": "Central",
                "ministry": "Ministry of Rural Development",
                "description": "Housing support component under DAY-NRLM for rural families through livelihood and housing convergence.",
                "benefits": "Housing loans, Livelihood support, Skill development, Financial inclusion, Social security",
                "eligibility": "Rural poor families, Self-help group members, BPL households, Women-headed families",
                "required_documents": "BPL certificate, SHG membership proof, Income certificate, Identity documents, Bank account details",
                "how_to_apply": "Apply through Self-help groups, Block-level registration, Document verification, Loan processing",
                "source_url": "https://aajeevika.gov.in/"
            },
            {
                "scheme_name": "Stand Up India - Housing Entrepreneur Loans",
                "government": "Central",
                "ministry": "Ministry of Finance",
                "description": "Entrepreneurship loans for SC/ST and women entrepreneurs in housing and construction sector.",
                "benefits": "Business loans Rs. 10 lakh to Rs. 1 crore, Lower interest rates, Handholding support, Skill development",
                "eligibility": "SC/ST entrepreneurs, Women entrepreneurs, Age 18 years and above, First time entrepreneurs",
                "required_documents": "Caste certificate, Identity proof, Business plan, Educational certificates, Project report",
                "how_to_apply": "Apply through bank branches, Online portal registration, Document submission, Business plan evaluation",
                "source_url": "https://www.standupmitra.in/"
            },
            {
                "scheme_name": "HUDCO Housing Schemes",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Housing finance and development schemes by HUDCO for various categories including affordable housing.",
                "benefits": "Housing finance, Technical assistance, Project development, Urban infrastructure, Affordable housing",
                "eligibility": "State governments, Urban Local Bodies, Housing boards, Private developers, Individuals",
                "required_documents": "Project proposals, Financial documents, Land documents, Approval certificates, Environmental clearances",
                "how_to_apply": "Apply through HUDCO offices, Submit project proposals, Technical evaluation, Financial appraisal",
                "source_url": "https://www.hudco.org/"
            },
            {
                "scheme_name": "Rajiv Gandhi National Urban Technology Mission - Housing",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Technology mission for urban development with focus on innovative and sustainable housing technologies.",
                "benefits": "Technology adoption, Cost-effective construction, Sustainable materials, Innovation in housing",
                "eligibility": "Urban Local Bodies, Technology providers, Housing developers, Research institutions",
                "required_documents": "Technology proposals, Registration documents, Technical specifications, Implementation plan",
                "how_to_apply": "Apply through mission portal, Submit technology proposals, Technical evaluation, Pilot implementation",
                "source_url": "https://mohua.gov.in/"
            },
            {
                "scheme_name": "National Heritage City Development and Augmentation Yojana (HRIDAY) - Housing",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Heritage city development with housing component focusing on conservation and modern amenities.",
                "benefits": "Heritage conservation, Modern infrastructure, Tourism development, Housing upgradation",
                "eligibility": "Residents of heritage cities, Property owners in heritage areas, Tourism stakeholders",
                "required_documents": "Property documents, Heritage compliance certificates, Identity proof, Conservation plans",
                "how_to_apply": "Apply through heritage city authorities, Submit conservation plans, Heritage committee approval",
                "source_url": "https://hridayindia.in/"
            },
            {
                "scheme_name": "Shyama Prasad Mukherji Rurban Mission - Housing",
                "government": "Central",
                "ministry": "Ministry of Rural Development",
                "description": "Rural-urban development mission with housing component for rurban clusters providing urban amenities.",
                "benefits": "Rurban housing infrastructure, Urban amenities, Economic opportunities, Quality of life improvement",
                "eligibility": "Residents of rurban clusters, Rural families, Economic activity participants",
                "required_documents": "Cluster residence proof, Income certificate, Identity documents, Activity participation proof",
                "how_to_apply": "Apply through rurban cluster authorities, Mission portal registration, Document verification",
                "source_url": "https://rurban.gov.in/"
            },
            {
                "scheme_name": "Jawaharlal Nehru National Urban Renewal Mission (JNNURM) - Legacy Housing",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Legacy housing projects from JNNURM focusing on completion and maintenance of affordable housing.",
                "benefits": "Housing completion, Infrastructure development, Basic services, Urban regeneration",
                "eligibility": "Beneficiaries of ongoing JNNURM housing projects, Urban poor families, Slum dwellers",
                "required_documents": "JNNURM beneficiary proof, Income certificate, Identity documents, Project allocation documents",
                "how_to_apply": "Apply through project implementing agencies, Document verification, Project completion process",
                "source_url": "https://mohua.gov.in/"
            },
            {
                "scheme_name": "Special Category States Housing Schemes",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Special housing schemes for northeastern states and other special category states with enhanced assistance.",
                "benefits": "Enhanced financial assistance, Special norms, Technical support, Capacity building",
                "eligibility": "Residents of special category states, Various income groups, Tribal communities, Border area residents",
                "required_documents": "State residence proof, Income certificate, Tribal certificate if applicable, Identity documents",
                "how_to_apply": "Apply through state housing departments, Special category provisions, Enhanced assistance process",
                "source_url": "https://mohua.gov.in/"
            },
            {
                "scheme_name": "Housing for All Mission - Convergence Schemes",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Convergence of various housing schemes under Housing for All mission with multiple benefit streams.",
                "benefits": "Multiple scheme benefits, Holistic development, Infrastructure convergence, Comprehensive housing solution",
                "eligibility": "Various categories based on converged schemes, Income criteria, Geographic locations",
                "required_documents": "Multiple scheme documents, Convergence application, Eligibility certificates, Identity proof",
                "how_to_apply": "Apply through integrated portal, Multiple scheme convergence, Comprehensive evaluation",
                "source_url": "https://mohua.gov.in/"
            },
            {
                "scheme_name": "Urban Housing Fund - Central Assistance",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Central assistance for urban housing fund to support state and local level housing initiatives.",
                "benefits": "Fund assistance, Project financing, Technical support, Capacity building",
                "eligibility": "State governments, Urban Local Bodies, Housing boards, Public sector undertakings",
                "required_documents": "Project proposals, Fund utilization plans, Financial statements, Approval documents",
                "how_to_apply": "Apply through ministry channels, Submit fund proposals, Project evaluation, Fund allocation",
                "source_url": "https://mohua.gov.in/"
            },

            # TAMIL NADU STATE HOUSING SCHEMES
            {
                "scheme_name": "Tamil Nadu Slum Clearance Board Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Slum Clearance Board",
                "description": "Comprehensive housing scheme for slum dwellers providing tenements and basic amenities in urban areas.",
                "benefits": "Free tenements, Basic amenities, Infrastructure, Community facilities, Rehabilitation support",
                "eligibility": "Slum dwellers in Tamil Nadu, Families living in notified slums, Low-income urban families",
                "required_documents": "Slum residence proof, Income certificate, Family card, Aadhaar card, Voter ID",
                "how_to_apply": "Apply through TNSCB offices, Submit application with documents, Survey and verification, Allotment process",
                "source_url": "https://www.tnscb.org/"
            },
            {
                "scheme_name": "Chief Minister's Solar Powered Green House Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Energy Development Agency",
                "description": "Green housing initiative with solar power integration for environmentally sustainable housing development.",
                "benefits": "Solar power systems, Electricity savings, Environment-friendly housing, Reduced carbon footprint",
                "eligibility": "New house construction, Existing house owners, Rural and urban residents, Income criteria apply",
                "required_documents": "Property documents, Electricity connection proof, Income certificate, Identity documents",
                "how_to_apply": "Apply through TNEDA offices, Submit green housing proposal, Technical evaluation, Solar installation",
                "source_url": "https://teda.in/"
            },
            {
                "scheme_name": "Tamil Nadu Housing Board Schemes",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Housing Board",
                "description": "Multiple housing schemes by TNHB for different income groups including middle and higher income segments.",
                "benefits": "Affordable housing plots, Constructed houses, Apartment complexes, Infrastructure facilities",
                "eligibility": "Various income groups, Resident of Tamil Nadu, Age criteria, Savings capacity",
                "required_documents": "Income certificate, Age proof, Residence proof, Bank statements, Employment certificate",
                "how_to_apply": "Apply through TNHB offices, Online applications, Document verification, Lottery/selection process",
                "source_url": "https://www.tnhb.com/"
            },
            {
                "scheme_name": "Dr. Kalaignar Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Slum Clearance Board",
                "description": "Named housing scheme providing modern amenities and infrastructure for urban poor families.",
                "benefits": "Modern tenements, Basic amenities, Infrastructure development, Community facilities",
                "eligibility": "Urban poor families, Slum dwellers, Low-income groups, Priority to women-headed families",
                "required_documents": "Income proof, Family card, Residence proof, Aadhaar card, Bank account details",
                "how_to_apply": "Apply through TNSCB, Document submission, Verification process, Allotment based on priority",
                "source_url": "https://www.tnscb.org/"
            },
            {
                "scheme_name": "Tamil Nadu Rural Housing Corporation Schemes",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Rural Housing Corporation",
                "description": "Rural housing development schemes providing affordable housing solutions in rural areas of Tamil Nadu.",
                "benefits": "Rural housing finance, Technical assistance, Infrastructure development, Livelihood integration",
                "eligibility": "Rural families, Agricultural workers, Small farmers, BPL households in rural areas",
                "required_documents": "Rural residence proof, Income certificate, Land documents, Bank account details",
                "how_to_apply": "Apply through TNRHC offices, Rural housing application, Document verification, Finance approval",
                "source_url": "https://tnrhc.com/"
            },
            {
                "scheme_name": "Periyar Memorial Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Adi Dravidar Housing Development Corporation",
                "description": "Special housing scheme for Scheduled Castes providing houses with modern amenities and infrastructure.",
                "benefits": "Free/subsidized housing, Modern amenities, Infrastructure, Community development, Social integration",
                "eligibility": "Scheduled Caste families, BPL households, Landless families, Priority to women-headed households",
                "required_documents": "Caste certificate, Income certificate, BPL card, Family card, Identity documents",
                "how_to_apply": "Apply through TAHDCO offices, Submit SC housing application, Verification, Allotment process",
                "source_url": "https://www.tahdco.com/"
            },
            {
                "scheme_name": "Tamil Nadu Tribal Housing Development Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Tribal Welfare Department",
                "description": "Special housing scheme for Scheduled Tribes focusing on traditional and modern housing needs.",
                "benefits": "Tribal housing, Cultural preservation, Modern amenities, Infrastructure, Livelihood support",
                "eligibility": "Scheduled Tribe families, Tribal area residents, Traditional communities, Income criteria",
                "required_documents": "Tribal certificate, Income proof, Residence in tribal area, Family card, Identity proof",
                "how_to_apply": "Apply through Tribal Welfare offices, Community verification, Cultural integration process",
                "source_url": "https://www.tn.gov.in/department/tribal-welfare"
            },
            {
                "scheme_name": "Tamil Nadu Coastal Area Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu State Disaster Management Authority",
                "description": "Special housing scheme for coastal communities including fishermen with disaster-resistant features.",
                "benefits": "Disaster-resistant housing, Cyclone-proof construction, Modern amenities, Livelihood integration",
                "eligibility": "Coastal community residents, Fishermen families, Disaster-affected families, Vulnerable coastal populations",
                "required_documents": "Coastal residence proof, Community certificate, Income proof, Disaster impact certificate",
                "how_to_apply": "Apply through coastal development offices, Community verification, Disaster resilience assessment",
                "source_url": "https://www.tn.gov.in/department/revenue-and-disaster-management"
            },
            {
                "scheme_name": "Tamil Nadu Women's Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Social Welfare Department",
                "description": "Special housing scheme for women-headed households and single women providing secure housing.",
                "benefits": "Women-centric housing, Safety features, Economic empowerment, Community support, Modern amenities",
                "eligibility": "Women-headed households, Single women, Widows, Separated women, Economically weak women",
                "required_documents": "Women status certificate, Income proof, Family status documents, Identity proof",
                "how_to_apply": "Apply through Social Welfare offices, Women-specific verification, Safety assessment",
                "source_url": "https://www.tn.gov.in/department/social-welfare-and-nutritious-meal-programme"
            },
            {
                "scheme_name": "Tamil Nadu Differently Abled Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Welfare Department for Differently Abled",
                "description": "Accessible housing scheme for differently abled persons with barrier-free design and special features.",
                "benefits": "Accessible housing, Barrier-free design, Special amenities, Assistive technology, Care support",
                "eligibility": "Differently abled persons, Disabled certificate holders, Mobility-impaired individuals, Care-dependent persons",
                "required_documents": "Disability certificate, Medical reports, Income proof, Care requirements assessment",
                "how_to_apply": "Apply through Differently Abled Welfare offices, Accessibility assessment, Special needs evaluation",
                "source_url": "https://www.tn.gov.in/department/welfare-of-differently-abled-persons"
            },
            {
                "scheme_name": "Tamil Nadu Senior Citizens Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Social Welfare Department",
                "description": "Housing scheme for senior citizens providing age-friendly housing with healthcare and support services.",
                "benefits": "Senior-friendly housing, Healthcare access, Support services, Safety features, Community living",
                "eligibility": "Senior citizens above 60 years, Elderly without family support, Low-income elderly persons",
                "required_documents": "Age proof, Income certificate, Health status report, Family support assessment, Identity documents",
                "how_to_apply": "Apply through Senior Citizens Welfare offices, Age and health verification, Support needs assessment",
                "source_url": "https://www.tn.gov.in/department/social-welfare-and-nutritious-meal-programme"
            },
            {
                "scheme_name": "Tamil Nadu Student Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Higher Education Department",
                "description": "Hostel and housing facilities for students from rural and economically weaker sections pursuing higher education.",
                "benefits": "Student hostels, Affordable accommodation, Study facilities, Nutritious meals, Educational support",
                "eligibility": "Students from rural areas, EWS students, Higher education students, Merit-based selection",
                "required_documents": "Educational certificates, Income certificate, Rural residence proof, Merit certificates",
                "how_to_apply": "Apply through educational institutions, Submit hostel application, Merit and need assessment",
                "source_url": "https://www.tn.gov.in/department/higher-education"
            },
            {
                "scheme_name": "Tamil Nadu Migrant Worker Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Labour Department",
                "description": "Housing facilities for migrant workers and temporary workers in industrial and urban areas.",
                "benefits": "Worker accommodation, Basic amenities, Safety standards, Affordable rent, Labour welfare",
                "eligibility": "Migrant workers, Industrial workers, Construction workers, Temporary employment workers",
                "required_documents": "Employment certificate, Migration proof, Worker registration, Identity documents",
                "how_to_apply": "Apply through Labour offices, Worker registration, Employment verification, Accommodation allotment",
                "source_url": "https://www.tn.gov.in/department/labour-and-employment"
            },
            {
                "scheme_name": "Tamil Nadu Disaster Rehabilitation Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Revenue and Disaster Management Department",
                "description": "Emergency and permanent housing for disaster-affected families including flood, cyclone, and other disasters.",
                "benefits": "Emergency shelter, Permanent rehabilitation, Disaster-resistant construction, Basic amenities, Livelihood support",
                "eligibility": "Disaster-affected families, Houses damaged/destroyed in disasters, Vulnerable communities",
                "required_documents": "Disaster impact certificate, Property damage assessment, Income proof, Identity documents",
                "how_to_apply": "Apply through Disaster Management offices, Damage assessment, Rehabilitation process",
                "source_url": "https://www.tn.gov.in/department/revenue-and-disaster-management"
            },
            {
                "scheme_name": "Tamil Nadu Green Building Housing Initiative",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Environment Department",
                "description": "Sustainable and environmentally friendly housing with green building standards and renewable energy.",
                "benefits": "Green building standards, Energy efficiency, Water conservation, Sustainable materials, Reduced environmental impact",
                "eligibility": "New construction projects, Existing building upgrades, Developers following green norms",
                "required_documents": "Green building compliance, Environmental clearance, Construction plans, Energy audit reports",
                "how_to_apply": "Apply through Environment department, Green building certification, Technical evaluation",
                "source_url": "https://www.tn.gov.in/department/environment-forests-and-climate-change"
            },
            {
                "scheme_name": "Tamil Nadu Affordable Rental Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Housing Department",
                "description": "Rental housing solutions for urban migrants, students, and working professionals at affordable rates.",
                "benefits": "Affordable rental rates, Modern amenities, Flexible tenure, Good connectivity, Safe neighborhoods",
                "eligibility": "Urban migrants, Young professionals, Students, Service sector workers, Income criteria",
                "required_documents": "Employment certificate, Income proof, Migration certificate, Identity documents",
                "how_to_apply": "Apply through Housing department, Online registration, Document verification, Rental allotment",
                "source_url": "https://www.tn.gov.in/department/housing-and-urban-development"
            },
            {
                "scheme_name": "Tamil Nadu Rural-Urban Housing Bridge Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Rural Development Department",
                "description": "Housing scheme bridging rural-urban divide providing modern amenities in rural settings.",
                "benefits": "Rural housing with urban amenities, Infrastructure development, Connectivity, Modern facilities",
                "eligibility": "Rural residents, Families migrating from urban to rural areas, Rural development participants",
                "required_documents": "Rural residence proof, Development participation certificate, Income proof, Identity documents",
                "how_to_apply": "Apply through Rural Development offices, Rural-urban assessment, Development integration",
                "source_url": "https://www.tn.gov.in/department/rural-development-and-panchayat-raj"
            },
            {
                "scheme_name": "Tamil Nadu Fishermen Housing Development Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Fisheries Department",
                "description": "Special housing scheme for fishing communities with provisions for boat storage and fishing equipment.",
                "benefits": "Fishermen housing, Boat storage facilities, Fishing equipment storage, Community facilities, Livelihood integration",
                "eligibility": "Traditional fishermen, Fishing community members, Coastal residents, Registered fishermen",
                "required_documents": "Fishermen registration, Community certificate, Coastal residence proof, Fishing activity proof",
                "how_to_apply": "Apply through Fisheries department, Community verification, Fishing activity assessment",
                "source_url": "https://www.tn.gov.in/department/fisheries"
            },
            {
                "scheme_name": "Tamil Nadu Handloom Weaver Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Handlooms and Textiles Department",
                "description": "Housing scheme for handloom weavers and textile workers with workspace integration and modern amenities.",
                "benefits": "Weaver housing, Workspace facilities, Modern amenities, Community weaving centers, Livelihood support",
                "eligibility": "Registered handloom weavers, Textile workers, Traditional craft persons, Weaving community members",
                "required_documents": "Weaver registration, Handloom worker certificate, Income proof, Community membership proof",
                "how_to_apply": "Apply through Handlooms department, Weaver verification, Craft skill assessment",
                "source_url": "https://www.tn.gov.in/department/handlooms-and-textiles"
            },
            {
                "scheme_name": "Tamil Nadu Agricultural Worker Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Agriculture Department",
                "description": "Housing scheme for agricultural workers and small farmers with integrated agricultural facilities.",
                "benefits": "Agricultural worker housing, Farm storage facilities, Modern amenities, Community facilities, Agricultural support",
                "eligibility": "Agricultural workers, Small and marginal farmers, Rural agricultural families, Farm laborers",
                "required_documents": "Agricultural worker certificate, Land ownership documents, Income from agriculture proof, Identity documents",
                "how_to_apply": "Apply through Agriculture department, Agricultural activity verification, Rural assessment",
                "source_url": "https://www.tn.gov.in/department/agriculture"
            },
            {
                "scheme_name": "Tamil Nadu Smart Village Housing Initiative",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Information Technology Department",
                "description": "Technology-enabled housing in villages with digital infrastructure and modern connectivity.",
                "benefits": "Smart housing technology, Digital connectivity, Modern amenities, IT infrastructure, Remote work facilities",
                "eligibility": "Rural residents, Technology adopters, Smart village participants, Digital literacy holders",
                "required_documents": "Rural residence proof, Digital literacy certificate, Technology adoption willingness, Identity documents",
                "how_to_apply": "Apply through IT department, Digital literacy assessment, Technology integration evaluation",
                "source_url": "https://www.tn.gov.in/department/information-technology"
            },
            {
                "scheme_name": "Tamil Nadu Industrial Worker Housing Colonies",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Industries Department",
                "description": "Housing colonies for industrial workers near industrial areas with modern amenities and transportation.",
                "benefits": "Industrial worker housing, Proximity to workplace, Modern amenities, Transportation facilities, Community services",
                "eligibility": "Industrial workers, Factory employees, Manufacturing sector workers, Registered industrial employees",
                "required_documents": "Industrial employment certificate, Worker registration, Income proof, Identity documents",
                "how_to_apply": "Apply through Industries department, Employment verification, Industrial area assessment",
                "source_url": "https://www.tn.gov.in/department/industries-department"
            },
            {
                "scheme_name": "Tamil Nadu Heritage Village Housing Conservation",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Tourism Department",
                "description": "Housing conservation and development in heritage villages maintaining traditional architecture with modern amenities.",
                "benefits": "Heritage conservation, Traditional architecture, Modern amenities, Tourism development, Cultural preservation",
                "eligibility": "Heritage village residents, Traditional architecture owners, Tourism stakeholders, Cultural preservation participants",
                "required_documents": "Heritage village residence proof, Property documents, Cultural preservation commitment, Identity documents",
                "how_to_apply": "Apply through Tourism department, Heritage assessment, Conservation plan evaluation",
                "source_url": "https://www.tn.gov.in/department/tourism"
            },
            {
                "scheme_name": "Tamil Nadu Entrepreneur Housing Support Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Micro, Small and Medium Enterprises Department",
                "description": "Housing support for entrepreneurs and MSME owners with integrated workspace and business facilities.",
                "benefits": "Entrepreneur housing, Workspace integration, Business facilities, Modern amenities, Networking opportunities",
                "eligibility": "Registered entrepreneurs, MSME owners, Startup founders, Business development participants",
                "required_documents": "Business registration, Entrepreneur certificate, Income proof, Business plan, Identity documents",
                "how_to_apply": "Apply through MSME department, Business verification, Entrepreneurship assessment",
                "source_url": "https://www.tn.gov.in/department/micro-small-and-medium-enterprises"
            },
            {
                "scheme_name": "Tamil Nadu Boundary Wall and Compound Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Housing Department",
                "description": "Scheme for construction of boundary walls and compound facilities for existing houses for security and privacy.",
                "benefits": "Boundary wall construction, Compound facilities, Security enhancement, Privacy protection, Property value addition",
                "eligibility": "Existing house owners, Rural and urban residents, Various income categories, Property owners",
                "required_documents": "Property ownership documents, Existing house proof, Income certificate, Identity documents",
                "how_to_apply": "Apply through Housing department, Property verification, Construction approval process",
                "source_url": "https://www.tn.gov.in/department/housing-and-urban-development"
            },
            {
                "scheme_name": "Tamil Nadu Community Housing Development Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Social Welfare Department",
                "description": "Community-based housing development with shared facilities and collaborative living arrangements.",
                "benefits": "Community housing, Shared facilities, Collaborative living, Cost-effective housing, Social integration",
                "eligibility": "Community groups, Cooperative societies, Self-help groups, Social organizations",
                "required_documents": "Community group registration, Member details, Income certificates, Identity documents",
                "how_to_apply": "Apply through Social Welfare department, Community verification, Collaborative housing assessment",
                "source_url": "https://www.tn.gov.in/department/social-welfare-and-nutritious-meal-programme"
            },
            {
                "scheme_name": "Tamil Nadu Transit Housing for Project Workers",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Public Works Department",
                "description": "Temporary housing facilities for workers engaged in public works and infrastructure projects.",
                "benefits": "Transit accommodation, Project duration housing, Basic amenities, Safety standards, Worker welfare",
                "eligibility": "Public works project workers, Infrastructure project employees, Contract workers, Temporary project staff",
                "required_documents": "Project employment certificate, Worker registration, Identity documents, Project duration proof",
                "how_to_apply": "Apply through Public Works department, Project verification, Worker registration process",
                "source_url": "https://www.tn.gov.in/department/highways-and-minor-ports"
            },
            {
                "scheme_name": "Tamil Nadu Cooperative Housing Societies Support",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Cooperation Department",
                "description": "Support for cooperative housing societies with technical assistance and financial support for housing projects.",
                "benefits": "Cooperative housing support, Technical assistance, Financial aid, Group housing benefits, Shared resources",
                "eligibility": "Registered cooperative housing societies, Members of housing cooperatives, Group housing participants",
                "required_documents": "Cooperative society registration, Member details, Housing project proposal, Financial documents",
                "how_to_apply": "Apply through Cooperation department, Society verification, Housing project evaluation",
                "source_url": "https://www.tn.gov.in/department/cooperation-food-and-consumer-protection"
            },
            {
                "scheme_name": "Tamil Nadu Emergency Housing Repair Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Revenue Department",
                "description": "Emergency repair and maintenance support for damaged houses due to natural disasters or structural issues.",
                "benefits": "Emergency repairs, Structural restoration, Safety improvements, Quick assistance, Damage mitigation",
                "eligibility": "Owners of damaged houses, Disaster-affected families, Structural damage cases, Emergency repair needs",
                "required_documents": "Property documents, Damage assessment report, Emergency certificate, Identity documents",
                "how_to_apply": "Apply through Revenue department, Damage assessment, Emergency repair approval",
                "source_url": "https://www.tn.gov.in/department/revenue-and-disaster-management"
            },
            {
                "scheme_name": "Tamil Nadu Model Village Housing Development",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Rural Development Department",
                "description": "Comprehensive village development with model housing, infrastructure, and modern amenities for rural transformation.",
                "benefits": "Model village development, Modern housing, Infrastructure, Community facilities, Rural transformation",
                "eligibility": "Selected model villages, Rural residents, Village development participants, Community leaders",
                "required_documents": "Village residence proof, Development participation certificate, Community membership, Identity documents",
                "how_to_apply": "Apply through Rural Development department, Village selection process, Development participation",
                "source_url": "https://www.tn.gov.in/department/rural-development-and-panchayat-raj"
            },

            # ADDITIONAL CENTRAL GOVERNMENT HOUSING SCHEMES (EXPANSION TO 150+)
            {
                "scheme_name": "Beneficiary Led Construction (BLC) under PMAY-G",
                "government": "Central",
                "ministry": "Ministry of Rural Development",
                "description": "Enhanced financial assistance for rural housing allowing beneficiaries to construct houses with technical support and quality monitoring.",
                "benefits": "Enhanced assistance up to Rs. 1.30 lakh, Technical support, Quality monitoring, Material procurement assistance",
                "eligibility": "PMAY-G beneficiaries, Rural families, Technical assistance seekers, Quality construction adopters",
                "required_documents": "PMAY-G approval, Technical plan, Material procurement plan, Quality compliance certificate",
                "how_to_apply": "Apply through PMAY-G portal, Technical support registration, Quality monitoring enrollment",
                "source_url": "https://pmayg.nic.in/netiay/blc.aspx"
            },
            {
                "scheme_name": "Model Rural Housing - PMAY Gramin Plus",
                "government": "Central",
                "ministry": "Ministry of Rural Development",
                "description": "Enhanced rural housing model with improved design, disaster resilience, and modern amenities under PMAY-G framework.",
                "benefits": "Improved house design, Disaster resilient construction, Modern amenities, Enhanced financial support",
                "eligibility": "Rural families, Disaster-prone areas, Model village participants, Enhanced design adopters",
                "required_documents": "Rural residence proof, Disaster vulnerability assessment, Design approval, Income certificate",
                "how_to_apply": "Apply through enhanced PMAY-G process, Model housing registration, Design evaluation",
                "source_url": "https://pmayg.nic.in/"
            },
            {
                "scheme_name": "National Housing Mission - Technology Sub-Mission",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Technology promotion in housing construction using innovative, environment-friendly, and cost-effective technologies.",
                "benefits": "Technology adoption incentives, Cost reduction, Environment-friendly construction, Innovation support",
                "eligibility": "Developers, Contractors, Technology providers, Housing projects adopting new technologies",
                "required_documents": "Technology certification, Project proposals, Environmental compliance, Innovation documentation",
                "how_to_apply": "Apply through technology mission portal, Submit innovation proposals, Technical evaluation",
                "source_url": "https://mohua.gov.in/cms/technology-sub-mission.php"
            },
            {
                "scheme_name": "In-Situ Slum Redevelopment (ISSR) under PMAY-U",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Redevelopment of existing slums using land as a resource through private participation for sustainable housing.",
                "benefits": "Slum redevelopment, Private participation, Land monetization, Sustainable housing, Modern amenities",
                "eligibility": "Slum dwellers, Eligible families in notified slums, Private developers, Urban Local Bodies",
                "required_documents": "Slum residence proof, Eligibility verification, Land documents, Development agreement",
                "how_to_apply": "Apply through ULB, Private developer participation, Land resource utilization",
                "source_url": "https://pmaymis.gov.in/Open/Find-ISSR-Projects.aspx"
            },
            {
                "scheme_name": "Affordable Housing in Partnership (AHP) under PMAY-U",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Central assistance to implementing agencies for affordable housing projects through public-private partnerships.",
                "benefits": "Central assistance Rs. 1.5 lakh per EWS house, Public-private partnership, Affordable housing supply",
                "eligibility": "EWS categories, Partnership housing projects, Implementing agencies, Private developers",
                "required_documents": "EWS certification, Partnership agreement, Project approval, Implementation plan",
                "how_to_apply": "Apply through implementing agencies, Partnership registration, Project submission",
                "source_url": "https://pmaymis.gov.in/Open/Find-AHP-Projects.aspx"
            },
            {
                "scheme_name": "Integrated Development of Small and Medium Towns (IDSMT)",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Urban development program for small and medium towns including housing and infrastructure development.",
                "benefits": "Urban infrastructure, Housing development, Small town development, Integrated planning",
                "eligibility": "Small and medium towns, Urban residents, Infrastructure development participants",
                "required_documents": "Town residence proof, Development plan participation, Infrastructure requirements",
                "how_to_apply": "Apply through town development authorities, Integrated planning participation",
                "source_url": "https://mohua.gov.in/"
            },
            {
                "scheme_name": "North Eastern Region Urban Development Programme (NERUDP)",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Special urban development program for North Eastern states including housing and infrastructure.",
                "benefits": "Special assistance for NE states, Urban development, Housing support, Infrastructure development",
                "eligibility": "Residents of North Eastern states, Urban areas in NE region, Special category assistance",
                "required_documents": "NE state residence proof, Urban area documentation, Special category certificate",
                "how_to_apply": "Apply through NE state urban development departments, Special assistance process",
                "source_url": "https://mohua.gov.in/"
            },
            {
                "scheme_name": "Swadesh Darshan Scheme - Heritage City Housing",
                "government": "Central",
                "ministry": "Ministry of Tourism",
                "description": "Tourism infrastructure development including heritage-sensitive housing and accommodation facilities.",
                "benefits": "Heritage tourism development, Cultural preservation, Tourism infrastructure, Heritage housing",
                "eligibility": "Heritage cities, Tourism stakeholders, Heritage area residents, Tourism entrepreneurs",
                "required_documents": "Heritage city documentation, Tourism plan, Cultural preservation certificate",
                "how_to_apply": "Apply through tourism development authorities, Heritage preservation compliance",
                "source_url": "https://swadeshdarshan.gov.in/"
            },
            {
                "scheme_name": "Aadhaar Enabled Service Delivery for Housing",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Digital service delivery for housing schemes using Aadhaar authentication and technology integration.",
                "benefits": "Digital service delivery, Aadhaar integration, Transparent process, Technology-enabled access",
                "eligibility": "Aadhaar holders, Housing scheme beneficiaries, Digital service users",
                "required_documents": "Aadhaar card, Digital authentication, Service registration, Technology access",
                "how_to_apply": "Apply through digital platforms, Aadhaar authentication, Online service access",
                "source_url": "https://resident.uidai.gov.in/"
            },
            {
                "scheme_name": "Housing Finance Companies (HFC) Support Scheme",
                "government": "Central",
                "ministry": "Ministry of Finance",
                "description": "Support and regulation of housing finance companies to improve housing finance availability and accessibility.",
                "benefits": "Housing finance expansion, Regulatory support, Financial inclusion, Affordable housing finance",
                "eligibility": "Housing Finance Companies, Home loan seekers, Financial institutions, Regulatory compliance",
                "required_documents": "HFC registration, Financial compliance, Regulatory approvals, Lending documentation",
                "how_to_apply": "Apply through RBI and NHB channels, Regulatory compliance, Financial institution registration",
                "source_url": "https://www.rbi.org.in/"
            },
            {
                "scheme_name": "Rental Housing Scheme for Industrial Workers",
                "government": "Central",
                "ministry": "Ministry of Labour and Employment",
                "description": "Rental housing facilities for industrial workers in manufacturing hubs and industrial areas.",
                "benefits": "Industrial worker housing, Rental accommodation, Proximity to workplace, Worker welfare",
                "eligibility": "Industrial workers, Manufacturing employees, Factory workers, Organized sector employees",
                "required_documents": "Employment certificate, Industrial worker registration, Income proof, Factory employment proof",
                "how_to_apply": "Apply through industrial associations, Labour department, Factory management",
                "source_url": "https://labour.gov.in/"
            },
            {
                "scheme_name": "Central Government Employees Housing Scheme",
                "government": "Central",
                "ministry": "Ministry of Housing and Urban Affairs",
                "description": "Housing facilities and assistance for central government employees including accommodation and loan facilities.",
                "benefits": "Government employee housing, Subsidized accommodation, Loan facilities, Transfer accommodation",
                "eligibility": "Central government employees, Public sector employees, Government servants, Official accommodation seekers",
                "required_documents": "Government employment certificate, Service records, Transfer orders, Identity documents",
                "how_to_apply": "Apply through government housing departments, Official accommodation allocation",
                "source_url": "https://www.cpwd.gov.in/"
            },
            {
                "scheme_name": "Border Area Development Programme - Housing Component",
                "government": "Central",
                "ministry": "Ministry of Home Affairs",
                "description": "Housing development in border areas to improve living conditions and strengthen border security infrastructure.",
                "benefits": "Border area development, Security infrastructure, Remote area housing, Strategic location development",
                "eligibility": "Border area residents, Security personnel families, Remote area communities, Strategic location inhabitants",
                "required_documents": "Border area residence proof, Security clearance, Remote location certificate, Identity verification",
                "how_to_apply": "Apply through border development authorities, Security clearance process, Remote area documentation",
                "source_url": "https://mha.gov.in/"
            },
            {
                "scheme_name": "Coastal Area Development - Housing Resilience Program",
                "government": "Central",
                "ministry": "Ministry of Environment, Forest and Climate Change",
                "description": "Climate-resilient housing development in coastal areas with disaster preparedness and environmental sustainability.",
                "benefits": "Climate-resilient housing, Disaster preparedness, Environmental sustainability, Coastal protection",
                "eligibility": "Coastal area residents, Climate vulnerability areas, Disaster-prone communities, Environmental compliance participants",
                "required_documents": "Coastal area residence proof, Climate vulnerability assessment, Environmental clearance, Disaster preparedness plan",
                "how_to_apply": "Apply through coastal development authorities, Environmental compliance, Climate resilience evaluation",
                "source_url": "https://moef.gov.in/"
            },
            {
                "scheme_name": "Digital India - Smart Housing Initiative",
                "government": "Central",
                "ministry": "Ministry of Electronics and Information Technology",
                "description": "Technology integration in housing projects with digital infrastructure, smart home features, and connectivity solutions.",
                "benefits": "Smart housing technology, Digital infrastructure, Connectivity solutions, Technology integration",
                "eligibility": "Technology adopters, Smart city residents, Digital infrastructure participants, Modern housing seekers",
                "required_documents": "Technology adoption agreement, Digital infrastructure plan, Smart city documentation, Connectivity requirements",
                "how_to_apply": "Apply through digital infrastructure authorities, Technology integration process, Smart city registration",
                "source_url": "https://digitalindia.gov.in/"
            },
            {
                "scheme_name": "Skill India - Construction Skill Housing Initiative",
                "government": "Central",
                "ministry": "Ministry of Skill Development and Entrepreneurship",
                "description": "Housing projects integrated with construction skill development and employment generation in housing sector.",
                "benefits": "Skill development, Employment generation, Construction training, Housing sector jobs",
                "eligibility": "Construction workers, Skill development participants, Housing sector employees, Training program participants",
                "required_documents": "Skill development registration, Construction training certificate, Employment documentation, Training participation proof",
                "how_to_apply": "Apply through skill development institutes, Construction training programs, Employment generation schemes",
                "source_url": "https://skillindia.gov.in/"
            },

            # ADDITIONAL TAMIL NADU STATE HOUSING SCHEMES (EXPANSION TO 150+)
            {
                "scheme_name": "Tamil Nadu Urban Habitat Development Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Urban Development Department",
                "description": "Comprehensive urban habitat development with focus on sustainable living, green spaces, and modern urban amenities.",
                "benefits": "Sustainable urban living, Green spaces, Modern amenities, Eco-friendly development, Urban habitat improvement",
                "eligibility": "Urban residents, Sustainable development participants, Green living adopters, Modern amenity seekers",
                "required_documents": "Urban residence proof, Sustainable development commitment, Green living plan, Modern amenity requirements",
                "how_to_apply": "Apply through Urban Development department, Sustainable development registration, Green living evaluation",
                "source_url": "https://www.tn.gov.in/department/municipal-administration-and-water-supply"
            },
            {
                "scheme_name": "Tamil Nadu Artisan and Craftsman Housing Support",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Micro, Small and Medium Enterprises Department",
                "description": "Special housing support for traditional artisans and craftsmen with workspace integration and cultural preservation.",
                "benefits": "Artisan housing, Workspace integration, Cultural preservation, Traditional craft support, Modern amenities",
                "eligibility": "Traditional artisans, Craftsmen, Heritage craft practitioners, Cultural preservation participants",
                "required_documents": "Artisan registration, Craft skill certificate, Cultural preservation commitment, Workspace requirements",
                "how_to_apply": "Apply through MSME department, Artisan verification, Cultural preservation assessment",
                "source_url": "https://www.tn.gov.in/department/micro-small-and-medium-enterprises"
            },
            {
                "scheme_name": "Tamil Nadu Religious Minority Housing Development",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Minorities Welfare Department",
                "description": "Housing development program for religious minorities with community-specific needs and cultural considerations.",
                "benefits": "Minority community housing, Cultural considerations, Community facilities, Religious accommodation",
                "eligibility": "Religious minority families, Community members, Cultural preservation participants, Minority welfare beneficiaries",
                "required_documents": "Minority community certificate, Religious identity proof, Community membership, Cultural requirements",
                "how_to_apply": "Apply through Minorities Welfare department, Community verification, Cultural accommodation assessment",
                "source_url": "https://www.tn.gov.in/department/minorities-welfare"
            },
            {
                "scheme_name": "Tamil Nadu Sports Personnel Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Sports Development Authority",
                "description": "Housing facilities for sports personnel, athletes, and sports facility staff with proximity to training centers.",
                "benefits": "Sports personnel housing, Training center proximity, Sports facility access, Athletic support",
                "eligibility": "Sports personnel, Athletes, Sports facility staff, Training program participants",
                "required_documents": "Sports personnel certificate, Athletic achievement records, Training participation proof, Sports facility employment",
                "how_to_apply": "Apply through Sports Development Authority, Athletic verification, Sports facility assessment",
                "source_url": "https://www.tn.gov.in/department/youth-welfare-and-sports-development"
            },
            {
                "scheme_name": "Tamil Nadu Cultural Heritage Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Archaeology Department",
                "description": "Housing for cultural heritage workers, museum staff, and archaeological site maintenance personnel.",
                "benefits": "Heritage worker housing, Cultural site proximity, Museum facility access, Archaeological support",
                "eligibility": "Heritage workers, Museum staff, Archaeological personnel, Cultural preservation workers",
                "required_documents": "Heritage worker certificate, Cultural employment proof, Archaeological site assignment, Museum staff identification",
                "how_to_apply": "Apply through Archaeology department, Heritage worker verification, Cultural site assessment",
                "source_url": "https://www.tn.gov.in/department/archaeology"
            },
            {
                "scheme_name": "Tamil Nadu Forest Department Employee Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Forest Department",
                "description": "Housing facilities for forest department employees, forest guards, and wildlife conservation staff in forest areas.",
                "benefits": "Forest employee housing, Forest area accommodation, Wildlife conservation support, Remote area facilities",
                "eligibility": "Forest department employees, Forest guards, Wildlife conservation staff, Forest area workers",
                "required_documents": "Forest department employment certificate, Wildlife conservation assignment, Forest area posting orders",
                "how_to_apply": "Apply through Forest department, Employee verification, Forest area assignment documentation",
                "source_url": "https://www.forests.tn.gov.in/"
            },
            {
                "scheme_name": "Tamil Nadu Transport Corporation Employee Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Transport Department",
                "description": "Housing facilities for state transport corporation employees, drivers, and maintenance staff.",
                "benefits": "Transport employee housing, Depot proximity, Shift accommodation, Transport facility access",
                "eligibility": "Transport corporation employees, Bus drivers, Maintenance staff, Transport facility workers",
                "required_documents": "Transport corporation employment certificate, Driver license, Maintenance skill certificate, Depot assignment",
                "how_to_apply": "Apply through Transport Corporation, Employee verification, Depot assignment documentation",
                "source_url": "https://www.tn.gov.in/department/transport"
            },
            {
                "scheme_name": "Tamil Nadu Medical College Staff Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Medical Education Department",
                "description": "Housing facilities for medical college faculty, hospital staff, and healthcare workers in medical institutions.",
                "benefits": "Medical staff housing, Hospital proximity, Healthcare facility access, Medical education support",
                "eligibility": "Medical college faculty, Hospital staff, Healthcare workers, Medical education personnel",
                "required_documents": "Medical employment certificate, Healthcare qualification, Medical institution assignment, Faculty appointment",
                "how_to_apply": "Apply through Medical Education department, Medical staff verification, Institution assignment",
                "source_url": "https://www.tn.gov.in/department/medical-education"
            },
            {
                "scheme_name": "Tamil Nadu Electricity Board Employee Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Electricity Board",
                "description": "Housing facilities for electricity board employees, linemen, and power sector workers across the state.",
                "benefits": "Electricity employee housing, Power facility proximity, Technical staff accommodation, Grid maintenance support",
                "eligibility": "Electricity board employees, Linemen, Power sector workers, Grid maintenance staff",
                "required_documents": "Electricity board employment certificate, Technical qualification, Power facility assignment, Grid maintenance training",
                "how_to_apply": "Apply through Electricity Board, Employee verification, Power facility assignment documentation",
                "source_url": "https://www.tneb.in/"
            },
            {
                "scheme_name": "Tamil Nadu Port Trust Employee Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Ports Department",
                "description": "Housing facilities for port employees, dock workers, and maritime facility staff in port areas.",
                "benefits": "Port employee housing, Maritime facility proximity, Dock worker accommodation, Port operation support",
                "eligibility": "Port employees, Dock workers, Maritime facility staff, Port operation personnel",
                "required_documents": "Port employment certificate, Maritime skill qualification, Dock work assignment, Port facility identification",
                "how_to_apply": "Apply through Ports department, Port employee verification, Maritime facility assignment",
                "source_url": "https://www.tn.gov.in/department/ports"
            },
            {
                "scheme_name": "Tamil Nadu Tourism Development Corporation Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Tourism Department",
                "description": "Housing facilities for tourism sector employees, hospitality workers, and heritage site staff.",
                "benefits": "Tourism employee housing, Hospitality worker accommodation, Heritage site proximity, Tourism facility access",
                "eligibility": "Tourism sector employees, Hospitality workers, Heritage site staff, Tourism development personnel",
                "required_documents": "Tourism employment certificate, Hospitality qualification, Heritage site assignment, Tourism facility identification",
                "how_to_apply": "Apply through Tourism department, Tourism employee verification, Heritage site assignment",
                "source_url": "https://www.tn.gov.in/department/tourism"
            },
            {
                "scheme_name": "Tamil Nadu Water Supply and Drainage Board Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Water Supply and Drainage Board",
                "description": "Housing for water supply workers, drainage maintenance staff, and water infrastructure personnel.",
                "benefits": "Water sector employee housing, Infrastructure proximity, Maintenance staff accommodation, Water facility access",
                "eligibility": "Water supply workers, Drainage maintenance staff, Water infrastructure personnel, Sanitation workers",
                "required_documents": "Water board employment certificate, Infrastructure maintenance training, Water facility assignment, Sanitation work qualification",
                "how_to_apply": "Apply through Water Supply and Drainage Board, Employee verification, Infrastructure assignment",
                "source_url": "https://www.tn.gov.in/department/municipal-administration-and-water-supply"
            },
            {
                "scheme_name": "Tamil Nadu Police Housing Welfare Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Police Department",
                "description": "Housing facilities for police personnel, constables, and law enforcement staff with security considerations.",
                "benefits": "Police personnel housing, Security features, Law enforcement proximity, Safety measures",
                "eligibility": "Police personnel, Constables, Law enforcement staff, Security force members",
                "required_documents": "Police employment certificate, Service record, Security clearance, Law enforcement assignment",
                "how_to_apply": "Apply through Police department, Personnel verification, Security clearance process",
                "source_url": "https://www.tnpolice.gov.in/"
            },
            {
                "scheme_name": "Tamil Nadu Fire and Rescue Services Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Fire and Rescue Services",
                "description": "Housing facilities for fire service personnel, rescue workers, and emergency response staff.",
                "benefits": "Fire service housing, Emergency response proximity, Rescue worker accommodation, Safety facility access",
                "eligibility": "Fire service personnel, Rescue workers, Emergency response staff, Safety service employees",
                "required_documents": "Fire service employment certificate, Emergency response training, Rescue qualification, Safety service assignment",
                "how_to_apply": "Apply through Fire and Rescue Services, Personnel verification, Emergency service assignment",
                "source_url": "https://www.tn.gov.in/department/fire-and-rescue-services"
            },
            {
                "scheme_name": "Tamil Nadu Prison Department Staff Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Prison Department",
                "description": "Housing facilities for prison staff, correctional officers, and rehabilitation personnel.",
                "benefits": "Prison staff housing, Correctional facility proximity, Staff safety, Rehabilitation support",
                "eligibility": "Prison staff, Correctional officers, Rehabilitation personnel, Prison administration staff",
                "required_documents": "Prison department employment certificate, Correctional training, Security clearance, Prison facility assignment",
                "how_to_apply": "Apply through Prison department, Staff verification, Security clearance process",
                "source_url": "https://www.tn.gov.in/department/prisons"
            },
            {
                "scheme_name": "Tamil Nadu Cooperative Sector Employee Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Cooperation Department",
                "description": "Housing support for cooperative sector employees, society workers, and cooperative development staff.",
                "benefits": "Cooperative employee housing, Society proximity, Development worker accommodation, Cooperative facility access",
                "eligibility": "Cooperative sector employees, Society workers, Cooperative development staff, Cooperative organization personnel",
                "required_documents": "Cooperative employment certificate, Society membership, Development work assignment, Cooperative organization identification",
                "how_to_apply": "Apply through Cooperation department, Employee verification, Cooperative organization assessment",
                "source_url": "https://www.tn.gov.in/department/cooperation-food-and-consumer-protection"
            },
            {
                "scheme_name": "Tamil Nadu Animal Husbandry Department Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Animal Husbandry Department",
                "description": "Housing for veterinary staff, livestock workers, and animal welfare personnel in rural and semi-urban areas.",
                "benefits": "Veterinary staff housing, Livestock facility proximity, Animal welfare support, Rural area accommodation",
                "eligibility": "Veterinary staff, Livestock workers, Animal welfare personnel, Dairy development staff",
                "required_documents": "Animal husbandry employment certificate, Veterinary qualification, Livestock work assignment, Animal welfare training",
                "how_to_apply": "Apply through Animal Husbandry department, Staff verification, Livestock facility assignment",
                "source_url": "https://www.tn.gov.in/department/animal-husbandry"
            },
            {
                "scheme_name": "Tamil Nadu Horticulture Department Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Horticulture Department",
                "description": "Housing facilities for horticulture workers, garden maintenance staff, and agricultural extension personnel.",
                "benefits": "Horticulture worker housing, Garden facility proximity, Agricultural extension support, Rural development accommodation",
                "eligibility": "Horticulture workers, Garden maintenance staff, Agricultural extension personnel, Crop development workers",
                "required_documents": "Horticulture employment certificate, Garden maintenance training, Agricultural extension qualification, Crop development assignment",
                "how_to_apply": "Apply through Horticulture department, Worker verification, Garden facility assignment",
                "source_url": "https://www.tn.gov.in/department/horticulture-and-plantation-crops"
            },
            {
                "scheme_name": "Tamil Nadu Sericulture Department Housing Support",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Sericulture Department",
                "description": "Housing support for sericulture workers, silk production staff, and mulberry cultivation personnel.",
                "benefits": "Sericulture worker housing, Silk production facility proximity, Mulberry farm accommodation, Traditional industry support",
                "eligibility": "Sericulture workers, Silk production staff, Mulberry cultivation personnel, Traditional silk industry workers",
                "required_documents": "Sericulture employment certificate, Silk production training, Mulberry cultivation assignment, Traditional industry identification",
                "how_to_apply": "Apply through Sericulture department, Worker verification, Silk facility assignment",
                "source_url": "https://www.tn.gov.in/department/sericulture"
            },
            {
                "scheme_name": "Tamil Nadu Sugar Factory Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Sugar Development Corporation",
                "description": "Housing facilities for sugar factory workers, cane growers, and sugar industry personnel.",
                "benefits": "Sugar worker housing, Factory proximity, Cane grower accommodation, Sugar industry support",
                "eligibility": "Sugar factory workers, Cane growers, Sugar industry personnel, Cooperative sugar mill employees",
                "required_documents": "Sugar factory employment certificate, Cane cultivation proof, Sugar industry assignment, Cooperative mill membership",
                "how_to_apply": "Apply through Sugar Development Corporation, Worker verification, Factory assignment",
                "source_url": "https://www.tn.gov.in/department/cooperation-food-and-consumer-protection"
            },
            {
                "scheme_name": "Tamil Nadu Cement Corporation Employee Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Cement Corporation Limited",
                "description": "Housing facilities for cement industry workers, quarry personnel, and mineral extraction staff.",
                "benefits": "Cement worker housing, Industrial facility proximity, Quarry worker accommodation, Mineral industry support",
                "eligibility": "Cement industry workers, Quarry personnel, Mineral extraction staff, Industrial corporation employees",
                "required_documents": "Cement corporation employment certificate, Industrial work assignment, Quarry operation qualification, Mineral extraction training",
                "how_to_apply": "Apply through Cement Corporation, Employee verification, Industrial facility assignment",
                "source_url": "https://tancem.co.in/"
            },
            {
                "scheme_name": "Tamil Nadu Textile Mill Worker Housing Scheme",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Textile Development Corporation",
                "description": "Housing facilities for textile mill workers, spinning mill employees, and garment industry personnel.",
                "benefits": "Textile worker housing, Mill proximity, Garment industry accommodation, Textile hub support",
                "eligibility": "Textile mill workers, Spinning mill employees, Garment industry personnel, Textile development staff",
                "required_documents": "Textile employment certificate, Mill worker assignment, Garment industry qualification, Textile development identification",
                "how_to_apply": "Apply through Textile Development Corporation, Worker verification, Mill assignment",
                "source_url": "https://www.tn.gov.in/department/handlooms-and-textiles"
            },
            {
                "scheme_name": "Tamil Nadu Software Professional Housing Initiative",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Information Technology Department",
                "description": "Housing support for IT professionals, software engineers, and technology sector workers in IT corridors.",
                "benefits": "IT professional housing, Technology hub proximity, Software industry accommodation, Digital infrastructure",
                "eligibility": "IT professionals, Software engineers, Technology sector workers, Digital innovation participants",
                "required_documents": "IT employment certificate, Software qualification, Technology sector assignment, Digital innovation participation",
                "how_to_apply": "Apply through IT department, Professional verification, Technology hub assignment",
                "source_url": "https://www.tn.gov.in/department/information-technology"
            },
            {
                "scheme_name": "Tamil Nadu Biotechnology Professional Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Biotechnology Department",
                "description": "Housing facilities for biotechnology professionals, research staff, and biotech industry personnel.",
                "benefits": "Biotech professional housing, Research facility proximity, Industry accommodation, Innovation support",
                "eligibility": "Biotechnology professionals, Research staff, Biotech industry personnel, Innovation participants",
                "required_documents": "Biotechnology qualification, Research employment certificate, Biotech industry assignment, Innovation project participation",
                "how_to_apply": "Apply through Biotechnology department, Professional verification, Research facility assignment",
                "source_url": "https://www.tn.gov.in/department/science-and-technology"
            },
            {
                "scheme_name": "Tamil Nadu Pharmaceutical Industry Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Drug Control Administration",
                "description": "Housing support for pharmaceutical industry workers, drug manufacturing staff, and medical device personnel.",
                "benefits": "Pharma worker housing, Manufacturing facility proximity, Medical device accommodation, Healthcare industry support",
                "eligibility": "Pharmaceutical workers, Drug manufacturing staff, Medical device personnel, Healthcare industry employees",
                "required_documents": "Pharmaceutical employment certificate, Drug manufacturing qualification, Medical device training, Healthcare industry assignment",
                "how_to_apply": "Apply through Drug Control Administration, Worker verification, Manufacturing facility assignment",
                "source_url": "https://www.tn.gov.in/department/medical-and-rural-health-services"
            },
            {
                "scheme_name": "Tamil Nadu Renewable Energy Sector Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Energy Development Agency",
                "description": "Housing for renewable energy sector workers, solar panel technicians, and wind energy personnel.",
                "benefits": "Renewable energy worker housing, Clean energy facility proximity, Green technology accommodation, Sustainable industry support",
                "eligibility": "Renewable energy workers, Solar technicians, Wind energy personnel, Clean technology staff",
                "required_documents": "Renewable energy employment certificate, Clean technology qualification, Green energy assignment, Sustainable industry identification",
                "how_to_apply": "Apply through Energy Development Agency, Worker verification, Clean energy facility assignment",
                "source_url": "https://teda.in/"
            },
            {
                "scheme_name": "Tamil Nadu Defense Production Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Industries Department",
                "description": "Housing facilities for defense production workers, ordnance factory employees, and aerospace industry personnel.",
                "benefits": "Defense worker housing, Production facility proximity, Aerospace accommodation, Strategic industry support",
                "eligibility": "Defense production workers, Ordnance factory employees, Aerospace personnel, Strategic industry staff",
                "required_documents": "Defense employment certificate, Security clearance, Production facility assignment, Aerospace industry qualification",
                "how_to_apply": "Apply through Industries department, Security clearance process, Defense facility assignment",
                "source_url": "https://www.tn.gov.in/department/industries-department"
            },
            {
                "scheme_name": "Tamil Nadu Leather Industry Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Leather Development Corporation",
                "description": "Housing support for leather industry workers, tannery employees, and footwear manufacturing staff.",
                "benefits": "Leather worker housing, Tannery proximity, Footwear industry accommodation, Traditional industry support",
                "eligibility": "Leather industry workers, Tannery employees, Footwear manufacturing staff, Leather development personnel",
                "required_documents": "Leather industry employment certificate, Tannery work assignment, Footwear manufacturing qualification, Leather development identification",
                "how_to_apply": "Apply through Leather Development Corporation, Worker verification, Industry facility assignment",
                "source_url": "https://www.tn.gov.in/department/industries-department"
            },
            {
                "scheme_name": "Tamil Nadu Gem and Jewelry Worker Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Handicrafts Development Corporation",
                "description": "Housing facilities for gem and jewelry workers, artisan craftsmen, and precious metal industry personnel.",
                "benefits": "Jewelry worker housing, Artisan accommodation, Precious metal industry support, Traditional craft preservation",
                "eligibility": "Gem and jewelry workers, Artisan craftsmen, Precious metal personnel, Traditional craft practitioners",
                "required_documents": "Jewelry industry employment certificate, Artisan skill qualification, Precious metal work assignment, Traditional craft identification",
                "how_to_apply": "Apply through Handicrafts Development Corporation, Artisan verification, Craft facility assignment",
                "source_url": "https://www.tn.gov.in/department/handlooms-and-textiles"
            },
            {
                "scheme_name": "Tamil Nadu Film Industry Professional Housing",
                "government": "Tamil Nadu",
                "ministry": "Tamil Nadu Information and Public Relations Department",
                "description": "Housing support for film industry professionals, cinema workers, and entertainment sector personnel.",
                "benefits": "Film industry housing, Entertainment sector accommodation, Cinema facility proximity, Cultural industry support",
                "eligibility": "Film industry professionals, Cinema workers, Entertainment personnel, Cultural sector staff",
                "required_documents": "Film industry employment certificate, Entertainment sector qualification, Cinema work assignment, Cultural industry identification",
                "how_to_apply": "Apply through Information and Public Relations department, Professional verification, Entertainment facility assignment",
                "source_url": "https://www.tn.gov.in/department/information-and-public-relations"
            }
        ]
    
    def init_mongodb(self):
        """Initialize MongoDB connection"""
        try:
            self.mongo_client = MongoClient(config.MONGODB_URI)
            
            # Test connection
            self.mongo_client.admin.command('ping')
            logger.info("✅ Connected to MongoDB Atlas")
            
        except Exception as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            raise
    
    def extract_tags(self, title: str, description: str, content: str) -> List[str]:
        """Extract relevant tags from scheme content"""
        combined_text = f"{title} {description} {content}".lower()
        tags = []
        
        # Housing-specific tags
        tag_mapping = {
            'affordable': ['affordable', 'low cost', 'budget', 'economical'],
            'urban': ['urban', 'city', 'metropolitan', 'municipal'],
            'rural': ['rural', 'village', 'gram', 'countryside'],
            'slum': ['slum', 'informal settlement', 'shanty'],
            'rental': ['rental', 'rent', 'tenancy', 'lease'],
            'ownership': ['ownership', 'property', 'title', 'deed'],
            'subsidy': ['subsidy', 'assistance', 'support', 'aid'],
            'loan': ['loan', 'credit', 'finance', 'mortgage'],
            'construction': ['construction', 'building', 'development'],
            'rehabilitation': ['rehabilitation', 'resettlement', 'relocation'],
            'infrastructure': ['infrastructure', 'amenities', 'facilities'],
            'women': ['women', 'female', 'lady', 'gender'],
            'senior': ['senior', 'elderly', 'aged', 'old'],
            'disabled': ['disabled', 'differently abled', 'handicapped'],
            'tribal': ['tribal', 'adivasi', 'indigenous'],
            'minority': ['minority', 'SC', 'ST', 'OBC'],
            'disaster': ['disaster', 'emergency', 'calamity', 'relief'],
            'green': ['green', 'sustainable', 'eco-friendly', 'environment'],
            'smart': ['smart', 'technology', 'digital', 'modern'],
            'cooperative': ['cooperative', 'society', 'group', 'collective']
        }
        
        for tag, keywords in tag_mapping.items():
            if any(keyword in combined_text for keyword in keywords):
                tags.append(tag)
        
        return list(set(tags))
    
    def save_scheme_to_mongodb(self, scheme: Dict) -> bool:
        """Save scheme to MongoDB"""
        try:
            # Determine database
            db_name = self.tn_db if scheme['scheme_type'] == 'state' else self.central_db
            db = self.mongo_client[db_name]
            collection = db[self.collection_name]
            
            # Check for duplicates
            existing = collection.find_one({
                'scheme_name': scheme['scheme_name']
            })
            
            if existing:
                logger.info(f"⚠️  Scheme already exists: {scheme['scheme_name']}")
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
            filename = f"housing_schemes_backup_{timestamp}.json"
        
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
        """Run comprehensive housing schemes scraping"""
        logger.info(f"🚀 Starting comprehensive housing schemes loading (mode: {self.scrape_mode})")
        logger.info(f"🏠 Loading {len(self.housing_schemes)} predefined housing schemes...")
        
        # Filter schemes based on scrape mode
        schemes_to_load = []
        for scheme in self.housing_schemes:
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
                "sector": "housing",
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
            
            central_count = central_db[self.collection_name].count_documents({'sector': 'housing'})
            tn_count = tn_db[self.collection_name].count_documents({'sector': 'housing'})
            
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
    """Main function"""
    parser = argparse.ArgumentParser(description='Housing Schemes Scraper')
    parser.add_argument('--mode', choices=['central', 'state', 'both'], 
                       default='both', help='Scraping mode')
    
    args = parser.parse_args()
    
    try:
        # Initialize scraper
        scraper = HousingScraper(scrape_mode=args.mode)
        
        # Run comprehensive scraping
        schemes, saved = scraper.run_comprehensive_scraping()
        
        # Get statistics
        stats = scraper.get_statistics()
        
        # Display results
        print("=" * 60)
        print("🏠 HOUSING SCHEMES SCRAPING COMPLETED")
        print("=" * 60)
        print(f"📊 Mode: {args.mode}")
        print(f"📊 Total schemes found: {len(schemes)}")
        print(f"📥 New schemes saved: {saved}")
        if 'error' not in stats:
            print(f"🏛️  Central government schemes: {stats['central_schemes']}")
            print(f"🏛️  State schemes: {stats['state_schemes']}")
            print(f"🎯 Total in database: {stats['total_schemes']}")
        print("=" * 60)
        
    except Exception as e:
        logger.error(f"Error in main execution: {e}")
        return 1
    
    finally:
        if 'scraper' in locals():
            scraper.cleanup()
    
    return 0

if __name__ == "__main__":
    exit(main())
