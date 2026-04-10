"""
medical_vocab.py
----------------
Comprehensive Hinglish/Hindi/English medical vocabulary.
Covers symptoms, body parts, duration markers, severity markers,
negation patterns, and comorbidity flags.

Import this into extractor.py
"""

# ── HINGLISH LANGUAGE DETECTION MARKERS ──────────────────────────────────────
# These words appearing in text = it's Hinglish

HINGLISH_MARKERS = {
    # pronouns / connectors
    "hai", "hain", "tha", "thi", "the", "mera", "meri", "mere",
    "mujhe", "mujhko", "mko", "apna", "apni", "apne",
    "bhai", "yaar", "dost", "aur", "nahi", "nhi", "nahin",
    "kya", "kyun", "kaise", "kab", "kahan", "kaun",
    "bahut", "bohot", "thoda", "thodi", "zyada", "kam",
    "se", "ko", "ka", "ki", "ke", "par", "pe", "mein", "mai",
    "wala", "wali", "wale", "bhi", "hi", "toh", "to",
    "abhi", "ab", "pehle", "baad", "phir", "fir",
    "subah", "shaam", "raat", "dopahar",
    "din", "roz", "ghanta", "minute", "hafte", "mahina",
    "accha", "theek", "sahi", "galat", "pata", "lagta", "lagti",
    "ho", "raha", "rahi", "rahe", "hota", "hoti",

    # common symptom words (doubles as language marker)
    "dard", "takleef", "pareshani", "problem", "bimari",
    "bukhar", "tez", "halka", "sar", "sir", "pet", "pait",
    "gala", "sans", "khansi", "khasi", "ulti", "chakkar",
    "thakan", "kamzori", "neend", "bhookh",
}

# ── BODY PARTS ────────────────────────────────────────────────────────────────

BODY_PART_MAP = {
    # head / face
    "sar": "head", "sir": "head", "head": "head", "maatha": "head", "matha": "forehead",
    "forehead": "forehead", "mathe": "forehead",
    "aankhein": "eyes", "aankh": "eyes", "ankh": "eyes", "eye": "eyes", "eyes": "eyes",
    "kaan": "ear", "ear": "ear", "ears": "ear",
    "naak": "nose", "nose": "nose",
    "muh": "mouth", "mooh": "mouth", "mouth": "mouth",
    "daant": "teeth", "dant": "teeth", "teeth": "teeth", "tooth": "teeth",
    "madi": "jaw", "jaw": "jaw",
    "gaal": "cheek", "cheek": "cheek",
    # throat / neck
    "gala": "throat", "gale": "throat", "throat": "throat", "neck": "neck",
    "gardan": "neck",
    # chest / respiratory
    "seena": "chest", "seene": "chest", "chest": "chest", "sena": "chest",
    "dil": "heart", "heart": "heart",
    # abdomen
    "pet": "stomach", "pait": "stomach", "stomach": "stomach", "abdomen": "stomach",
    "belly": "stomach", "tummy": "stomach", "navel": "navel", "naabhi": "navel",
    "liver": "liver", "jigar": "liver",
    "aamashay": "stomach",
    # back
    "peeth": "back", "kamar": "lower back", "back": "back",
    "lower back": "lower back", "spine": "spine", "reedh": "spine",
    # limbs
    "haath": "hand", "haath mein": "hand", "hand": "hand", "hands": "hand",
    "ungli": "finger", "finger": "finger", "anguthi": "thumb",
    "pair": "leg", "paon": "leg", "paer": "leg", "leg": "leg", "legs": "leg",
    "ghutna": "knee", "knee": "knee", "tibiya": "shin",
    "ankle": "ankle", "takna": "ankle",
    "kandha": "shoulder", "shoulder": "shoulder",
    "kohni": "elbow", "elbow": "elbow",
    "kalai": "wrist", "wrist": "wrist",
    # skin
    "chamdi": "skin", "skin": "skin", "jild": "skin",
    # groin / private
    "kamar ke neeche": "lower abdomen", "private parts": "groin",
    # head internals
    "dimag": "brain", "brain": "brain",
}

# ── SYMPTOMS ──────────────────────────────────────────────────────────────────

SYMPTOM_MAP = {
    # pain variants
    "dard": "pain", "takleef": "pain", "dukh": "pain", "peeda": "pain",
    "pain": "pain", "ache": "pain", "aching": "pain", "sore": "soreness",
    "jalan": "burning pain", "jalан": "burning pain", "burning": "burning pain",
    "chubhan": "stabbing pain", "stabbing": "stabbing pain",
    "throbbing": "throbbing pain", "pulsing": "throbbing pain",

    # fever
    "bukhar": "fever", "bukhaar": "fever", "fever": "fever",
    "temperature": "fever", "tez bukhar": "high fever",
    "thandi": "chills", "kaampna": "chills", "chills": "chills",
    "thand lagni": "chills", "sweating": "sweating", "pasina": "sweating",
    "night sweats": "night sweats",

    # respiratory
    "khansi": "cough", "khasi": "cough", "cough": "cough",
    "khaansi": "cough", "sukhi khansi": "dry cough", "dry cough": "dry cough",
    "balgam": "productive cough", "phlegm": "productive cough",
    "sans": "breathlessness", "saans": "breathlessness",
    "sans lene mein takleef": "breathlessness",
    "breathless": "breathlessness", "breathlessness": "breathlessness",
    "shortness of breath": "breathlessness", "dyspnea": "breathlessness",
    "wheezing": "wheezing", "seeti": "wheezing",

    # GI
    "ulti": "vomiting", "vomit": "vomiting", "vomiting": "vomiting",
    "ubbakaayi": "nausea", "matli": "nausea", "nausea": "nausea",
    "nauseous": "nausea", "ji machlana": "nausea",
    "dast": "diarrhea", "loose motion": "diarrhea", "diarrhea": "diarrhea",
    "diarrhoea": "diarrhea", "potthi": "diarrhea",
    "kabz": "constipation", "constipation": "constipation",
    "gas": "gas", "afara": "bloating", "bloating": "bloating",
    "acidity": "acidity", "acid reflux": "acid reflux", "jalan seene mein": "acid reflux",
    "appetite loss": "loss of appetite", "bhookh nahi": "loss of appetite",
    "bhookh kam": "loss of appetite",

    # neurological
    "chakkar": "dizziness", "dizzy": "dizziness", "dizziness": "dizziness",
    "behoshi": "fainting", "faint": "fainting", "fainting": "fainting",
    "sir ghoomna": "vertigo", "vertigo": "vertigo",
    "jhanjhnahat": "tingling", "tingling": "tingling", "numbness": "numbness",
    "soonapan": "numbness", "seizure": "seizure", "fits": "seizure",
    "mirgi": "seizure",
    "confusion": "confusion", "ghabrahat": "anxiety",

    # fatigue / general
    "thakan": "fatigue", "thakaan": "fatigue", "tired": "fatigue",
    "fatigue": "fatigue", "exhaustion": "fatigue",
    "kamzori": "weakness", "weakness": "weakness", "weak": "weakness",
    "neend nahi": "insomnia", "insomnia": "insomnia", "neend zyada": "hypersomnia",

    # skin
    "kharish": "itching", "itching": "itching", "itch": "itching",
    "daane": "rash", "rash": "rash", "pimples": "acne", "muhase": "acne",
    "sujan": "swelling", "swelling": "swelling", "soojan": "swelling",
    "lali": "redness", "redness": "redness",
    "neelapan": "bruising", "bruise": "bruising",
    "ghav": "wound", "wound": "wound", "zakhm": "wound",

    # urinary
    "peshab mein jalan": "burning urination", "burning urination": "burning urination",
    "peshab zyada": "frequent urination", "frequent urination": "frequent urination",
    "blood in urine": "hematuria", "peshab mein khoon": "hematuria",

    # cardiac
    "dil ki dharkan": "palpitations", "palpitations": "palpitations",
    "dil tez": "palpitations", "chest tightness": "chest tightness",
    "seena bhari": "chest tightness",

    # musculoskeletal
    "akadna": "stiffness", "stiffness": "stiffness", "jodo mein dard": "joint pain",
    "joint pain": "joint pain", "muscle pain": "muscle pain",
    "maansपeshiyon mein dard": "muscle pain",

    # eye / ENT
    "aankhein laal": "red eyes", "red eyes": "red eyes",
    "aankhon se paani": "watery eyes", "watery eyes": "watery eyes",
    "dhundhla dikhna": "blurred vision", "blurred vision": "blurred vision",
    "kaan mein dard": "ear pain", "ear pain": "ear pain",
    "kaan se paani": "ear discharge",
    "naak band": "nasal congestion", "nasal congestion": "nasal congestion",
    "naak behna": "runny nose", "runny nose": "runny nose",
    "sardi": "cold", "cold": "cold", "flu": "flu",

    # mental health signals
    "ghabrahat": "anxiety", "anxiety": "anxiety",
    "udaasi": "depression", "depression": "depression",
    "ghabrana": "panic", "panic": "panic",
}

# ── SEVERITY MODIFIERS ────────────────────────────────────────────────────────
# These amplify or reduce extracted symptom severity

SEVERITY_AMPLIFIERS = {
    "bahut": 1.5, "bohot": 1.5, "zyada": 1.3, "tez": 1.4,
    "severe": 2.0, "intense": 1.8, "unbearable": 2.5,
    "ekdum": 1.5, "bilkul": 1.2, "buri tarah": 2.0,
    "extreme": 2.0, "worst": 2.5, "horrible": 2.0,
    "very": 1.5, "really": 1.3, "so much": 1.5,
}

SEVERITY_REDUCERS = {
    "thoda": 0.5, "thodi": 0.5, "halka": 0.4, "halki": 0.4,
    "mild": 0.4, "slight": 0.4, "little": 0.5,
    "kam": 0.6, "zara": 0.5, "thoda sa": 0.4,
}

# ── DURATION PATTERNS ─────────────────────────────────────────────────────────
# Used by regex in extractor.py

DURATION_UNITS_TO_DAYS = {
    "din": 1, "day": 1, "days": 1,
    "ghanta": 1/24, "hour": 1/24, "hours": 1/24,
    "hafte": 7, "week": 7, "weeks": 7,
    "mahina": 30, "month": 30, "months": 30,
    "saal": 365, "year": 365, "years": 365,
    "minute": 1/1440, "minutes": 1/1440,
}

# ── HIGH RISK FLAGS ───────────────────────────────────────────────────────────
# Any of these → escalation level RED immediately

RED_FLAG_SYMPTOMS = {
    "chest pain", "chest tightness", "breathlessness",
    "fainting", "seizure", "vomiting",
    "hematuria", "palpitations", "burning pain",
    "blurred vision", "confusion", "numbness",
    "stabbing pain",
}

RED_FLAG_COMBOS = [
    # (symptom, body_part) tuples
    ("pain", "chest"),
    ("pain", "heart"),
    ("swelling", "face"),
    ("pain", "jaw"),        # cardiac referred pain
    ("pain", "left arm"),   # cardiac referred pain
    ("numbness", "face"),
    ("weakness", "face"),   # stroke signs
]

YELLOW_FLAG_SYMPTOMS = {
    "fever", "high fever", "diarrhea", "pain",
    "dizziness", "fatigue", "weakness", "joint pain",
    "muscle pain", "rash", "burning urination",
    "loss of appetite", "night sweats",
}

# Duration thresholds (days) → escalation bump
DURATION_YELLOW_THRESHOLD = 2   # > 2 days → yellow at minimum
DURATION_RED_THRESHOLD = 7      # > 7 days → red at minimum
