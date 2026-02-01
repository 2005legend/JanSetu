"""
Initial government schemes data for JanSetu
"""

INITIAL_SCHEMES = [
    {
        "scheme_id": "pm_kisan",
        "scheme_name": "PM-KISAN",
        "department": "Agriculture & Farmers Welfare",
        "portal_url": "https://pmkisan.gov.in/",
        "demo_portal_url": "https://mellow-maamoul-124bc4.netlify.app/",
        "description": "Income support scheme for farmers providing Rs. 6000 per year",
        "keywords": ["farmer", "agriculture", "income", "kisan", "crop", "farming", "किसान", "खेती"],
        "form_fields": [
            # Personal Details
            {
                "field_id": "name",
                "field_name": "Farmer Name / किसान का नाम",
                "field_type": "text",
                "required": True,
                "selector": "input[placeholder*='Name'], input[name*='name'], #farmerName",
                "hindi_label": "किसान का नाम"
            },
            {
                "field_id": "fathers_name",
                "field_name": "Father's Name / पिता का नाम",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='father'], #fatherName",
                "hindi_label": "पिता का नाम"
            },
            {
                "field_id": "gender",
                "field_name": "Gender / लिंग",
                "field_type": "dropdown",
                "required": True,
                "selector": "select[name*='gender'], #gender",
                "options": ["Male/पुरुष", "Female/महिला", "Other/अन्य"],
                "hindi_label": "लिंग"
            },
            {
                "field_id": "dob",
                "field_name": "Date of Birth / जन्म तिथि",
                "field_type": "date",
                "required": True,
                "selector": "input[type='date'], input[name*='dob'], #dob",
                "hindi_label": "जन्म तिथि"
            },
            {
                "field_id": "category",
                "field_name": "Category / श्रेणी",
                "field_type": "dropdown",
                "required": True,
                "selector": "select[name*='category'], #category",
                "options": ["General/सामान्य", "SC/अनुसूचित जाति", "ST/अनुसूचित जनजाति", "OBC/अन्य पिछड़ा वर्ग"],
                "hindi_label": "श्रेणी"
            },
            # Identification Details
            {
                "field_id": "aadhaar",
                "field_name": "Aadhaar Number / आधार नंबर",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='aadhaar'], input[name*='aadhar'], #aadhaarNumber",
                "validation": "12 digits",
                "hindi_label": "आधार नंबर"
            },
            {
                "field_id": "mobile",
                "field_name": "Mobile Number / मोबाइल नंबर",
                "field_type": "text",
                "required": True,
                "selector": "input[type='tel'], input[name*='mobile'], input[name*='phone'], #mobileNumber",
                "validation": "10 digits",
                "hindi_label": "मोबाइल नंबर"
            },
            # Bank Account Details
            {
                "field_id": "bank_name",
                "field_name": "Bank Name / बैंक का नाम",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='bank'], #bankName",
                "hindi_label": "बैंक का नाम"
            },
            {
                "field_id": "bank_account",
                "field_name": "Bank Account Number / बैंक खाता संख्या",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='account'], #bankAccount",
                "hindi_label": "बैंक खाता संख्या"
            },
            {
                "field_id": "ifsc_code",
                "field_name": "IFSC Code / आईएफएससी कोड",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='ifsc'], #ifscCode",
                "validation": "11 characters",
                "hindi_label": "आईएफएससी कोड"
            },
            # Land Details
            {
                "field_id": "land_size",
                "field_name": "Land Size (Hectares) / भूमि का आकार (हेक्टेयर)",
                "field_type": "number",
                "required": True,
                "selector": "input[name*='land'], input[name*='area'], #landSize",
                "hindi_label": "भूमि का आकार"
            },
            # Address Details
            {
                "field_id": "state",
                "field_name": "State / राज्य",
                "field_type": "dropdown",
                "required": True,
                "selector": "select[name*='state'], #state",
                "hindi_label": "राज्य"
            },
            {
                "field_id": "district",
                "field_name": "District / जिला",
                "field_type": "dropdown",
                "required": True,
                "selector": "select[name*='district'], #district",
                "hindi_label": "जिला"
            },
            {
                "field_id": "village",
                "field_name": "Village / गांव",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='village'], #village",
                "hindi_label": "गांव"
            },
            {
                "field_id": "pincode",
                "field_name": "PIN Code / पिन कोड",
                "field_type": "text",
                "required": True,
                "selector": "input[name*='pin'], input[name*='zip'], #pincode",
                "validation": "6 digits",
                "hindi_label": "पिन कोड"
            }
        ],
        "eligibility_criteria": {
            "land_holding": "up to 2 hectares",
            "farmer_category": "small and marginal farmers",
            "citizenship": "Indian",
            "age": "18 years and above"
        },
        "supported_languages": ["hindi", "english"],
        "required_documents": [
            "Aadhaar Card",
            "Land Ownership Documents (Khatauni/Khasra/7-12)",
            "Bank Passbook/Cancelled Cheque"
        ]
    },
    {
        "scheme_id": "crop_insurance",
        "scheme_name": "Pradhan Mantri Fasal Bima Yojana",
        "department": "Agriculture & Farmers Welfare",
        "portal_url": "https://pmfby.gov.in/",
        "description": "Crop insurance scheme to protect farmers against crop loss",
        "keywords": ["crop", "insurance", "fasal", "bima", "loss", "damage", "flood", "drought"],
        "form_fields": [
            {
                "field_id": "farmer_name",
                "field_name": "Farmer Name",
                "field_type": "text",
                "required": True,
                "selector": "#farmer_name"
            },
            {
                "field_id": "aadhaar",
                "field_name": "Aadhaar Number",
                "field_type": "text",
                "required": True,
                "selector": "#aadhaar"
            },
            {
                "field_id": "crop_type",
                "field_name": "Crop Type",
                "field_type": "dropdown",
                "required": True,
                "selector": "#cropType"
            },
            {
                "field_id": "area",
                "field_name": "Cultivated Area (in hectares)",
                "field_type": "number",
                "required": True,
                "selector": "#area"
            }
        ],
        "eligibility_criteria": {
            "farmer_type": "all farmers",
            "crop_type": "notified crops",
            "area": "as per land records"
        },
        "supported_languages": ["hindi", "english"]
    },
    {
        "scheme_id": "ayushman_bharat",
        "scheme_name": "Ayushman Bharat - PM-JAY",
        "department": "Health & Family Welfare",
        "portal_url": "https://pmjay.gov.in/",
        "description": "Health insurance scheme providing coverage up to Rs. 5 lakh per family",
        "keywords": ["health", "insurance", "medical", "hospital", "treatment", "ayushman"],
        "form_fields": [
            {
                "field_id": "head_name",
                "field_name": "Head of Family Name",
                "field_type": "text",
                "required": True,
                "selector": "#headName"
            },
            {
                "field_id": "aadhaar",
                "field_name": "Aadhaar Number",
                "field_type": "text",
                "required": True,
                "selector": "#aadhaar"
            },
            {
                "field_id": "family_size",
                "field_name": "Family Size",
                "field_type": "number",
                "required": True,
                "selector": "#familySize"
            },
            {
                "field_id": "income",
                "field_name": "Annual Income",
                "field_type": "number",
                "required": True,
                "selector": "#income"
            }
        ],
        "eligibility_criteria": {
            "income": "below poverty line",
            "category": "vulnerable families",
            "coverage": "secondary and tertiary care"
        },
        "supported_languages": ["hindi", "english"]
    },
    {
        "scheme_id": "pm_kisan_pension",
        "scheme_name": "PM Kisan Maandhan Yojana",
        "department": "Agriculture & Farmers Welfare",
        "portal_url": "https://maandhan.in/",
        "description": "Pension scheme for small and marginal farmers",
        "keywords": ["pension", "kisan", "maandhan", "retirement", "old age", "farmer"],
        "form_fields": [
            {
                "field_id": "name",
                "field_name": "Farmer Name",
                "field_type": "text",
                "required": True,
                "selector": "#name"
            },
            {
                "field_id": "aadhaar",
                "field_name": "Aadhaar Number",
                "field_type": "text",
                "required": True,
                "selector": "#aadhaar"
            },
            {
                "field_id": "age",
                "field_name": "Age",
                "field_type": "number",
                "required": True,
                "selector": "#age"
            },
            {
                "field_id": "bank_account",
                "field_name": "Bank Account Number",
                "field_type": "text",
                "required": True,
                "selector": "#bankAccount"
            }
        ],
        "eligibility_criteria": {
            "age": "18-40 years for entry",
            "land_holding": "up to 2 hectares",
            "farmer_type": "small and marginal farmers"
        },
        "supported_languages": ["hindi", "english"]
    },
    {
        "scheme_id": "disaster_relief",
        "scheme_name": "State Disaster Response Fund",
        "department": "Disaster Management",
        "portal_url": "https://ndma.gov.in/",
        "description": "Financial assistance for disaster-affected people",
        "keywords": ["disaster", "relief", "flood", "drought", "cyclone", "earthquake", "damage"],
        "form_fields": [
            {
                "field_id": "applicant_name",
                "field_name": "Applicant Name",
                "field_type": "text",
                "required": True,
                "selector": "#applicantName"
            },
            {
                "field_id": "aadhaar",
                "field_name": "Aadhaar Number",
                "field_type": "text",
                "required": True,
                "selector": "#aadhaar"
            },
            {
                "field_id": "disaster_type",
                "field_name": "Type of Disaster",
                "field_type": "dropdown",
                "required": True,
                "selector": "#disasterType"
            },
            {
                "field_id": "damage_details",
                "field_name": "Damage Details",
                "field_type": "text",
                "required": True,
                "selector": "#damageDetails"
            }
        ],
        "eligibility_criteria": {
            "affected_area": "declared disaster area",
            "damage_type": "house, crop, livestock, etc.",
            "verification": "required by local authorities"
        },
        "supported_languages": ["hindi", "english"]
    },
    {
        "scheme_id": "netlify_demo",
        "scheme_name": "Netlify Demo Site",
        "department": "Demo Department",
        "portal_url": "https://mellow-maamoul-124bc4.netlify.app/",
        "description": "Demo integration for Netlify hosted site",
        "keywords": ["demo", "website", "test", "login", "fill", "form"],
        "form_fields": [
            {
                "field_id": "name",
                "field_name": "Name",
                "field_type": "text",
                "required": True,
                "selector": "input[placeholder*='Name'], input[name*='name']"
            },
            {
                "field_id": "email",
                "field_name": "Email",
                "field_type": "text",
                "required": True,
                "selector": "input[type='email']"
            },
             {
                "field_id": "problem",
                "field_name": "Message/Problem",
                "field_type": "text",
                "required": True,
                "selector": "textarea, input[placeholder*='Message']"
            }
        ],
        "eligibility_criteria": {
            "demo": "open to all"
        },
        "supported_languages": ["hindi", "english"]
    }
]


async def populate_initial_schemes(db_manager):
    """Populate database with initial schemes"""
    from loguru import logger
    
    try:
        for scheme in INITIAL_SCHEMES:
            await db_manager.add_government_scheme(scheme)
            logger.info(f"✅ Added scheme: {scheme['scheme_name']}")
        
        logger.info("🎉 All initial schemes populated successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error populating schemes: {str(e)}")
        return False