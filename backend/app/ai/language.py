"""
Advanced Multilingual & WhatsApp-Style Banglish NLU Engine.

Detects:
- Bengali (Unicode বাংলা)
- Banglish (Bengali in Latin script, including informal spellings: amr, kmn, hbe, a6e, vlo, biya, krbo, etc.)
- Hindi (Unicode देवनागरी)
- Hinglish (Hindi in Latin script)
- Mixed Bengali-English & Mixed Hindi-English
- English
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

BENGALI_SCRIPT_RE = re.compile(r"[\u0980-\u09FF]")
DEVANAGARI_SCRIPT_RE = re.compile(r"[\u0900-\u097F]")
LATIN_WORD_RE = re.compile(r"[a-zA-Z0-9']+")

# WhatsApp / SMS Banglish spelling normalization map
BANGLISH_SYNONYMS: Dict[str, str] = {
    "amr": "amar",
    "amaar": "amar",
    "tmr": "tomar",
    "kmn": "kemon",
    "kmon": "kemon",
    "kmne": "kemne",
    "hbe": "hobe",
    "hba": "hobe",
    "hoba": "hobe",
    "hoye": "hoy",
    "a6e": "ache",
    "achhe": "ache",
    "ase": "ache",
    "acche": "ache",
    "valo": "bhalo",
    "vlo": "bhalo",
    "bhlo": "bhalo",
    "biya": "biye",
    "bie": "biye",
    "biyah": "biye",
    "chakori": "chakri",
    "cakri": "chakri",
    "kothai": "kothay",
    "kotha": "kothay",
    "jeevan": "jibon",
    "jibone": "jibon",
    "jiboner": "jibon",
    "vobisshot": "bhobisshot",
    "bhobisshot": "bhobisshot",
    "vobishot": "bhobisshot",
    "bhobishot": "bhobisshot",
    "krbo": "korbo",
    "koro": "korbo",
    "korte": "korbo",
    "chaii": "chai",
    "chay": "chai",
    "vagge": "bhagge",
    "vaggo": "bhaggo",
    "bhagge": "bhagge",
    "jwar": "jawar",
    "jaoar": "jawar",
    "poisa": "poisha",
    "poysa": "poisha",
    "ashbe": "asbe",
    "pbo": "pabo",
    "dosh": "dosha",
    "shani": "shani",
    "soni": "shani",
    "mangal": "mangal",
    "mongol": "mangal",
    "rashi": "rashi",
    "rasi": "rashi",
    "rashii": "rashi",
    "kundali": "kundli",
    "kosti": "kundli",
    "kushti": "kundli",
    "bidesh": "bidesh",
    "bideshe": "bidesh",
    "valobasha": "bhalobasha",
    "bhalobasa": "bhalobasha",
    "subho": "shubh",
    "shubho": "shubh",
    "bolona": "bolo",
    "plz": "please",
    "pls": "please",
    "hat": "haat",
    "haath": "haat",
}

BANGLISH_MARKERS = {
    "amar", "tomar", "amader", "tumi", "ami", "kemon", "kobe", "ki", "keno", "kothay",
    "hobe", "hoy", "ache", "nei", "bhalo", "biye", "chakri", "bhagge", "bhaggo",
    "jibon", "bhobisshot", "korbo", "korbe", "koro", "jante", "chai", "bolo", "bolun",
    "cholche", "jabe", "asbe", "pabo", "jawar", "jog", "naki", "ebong", "ar",
    "jonno", "sathe", "shathe", "taka", "poisha", "bidesh", "kon", "dosh", "te", "er",
    "shomoy", "somoy", "kivabe", "kibhabe", "porashona", "paribar", "manush", "meye", "chele",
    "bhalobasha", "prem", "shubh", "haat", "remedy", "protikar",
}

HINGLISH_MARKERS = {
    "mera", "meri", "mere", "tumhara", "aapka", "kaisa", "kaisi", "kaise", "kab", "kya",
    "kyun", "kahan", "hogi", "hoga", "honge", "hai", "hain", "nahi", "nahin", "acha",
    "accha", "shaadi", "shadi", "vivah", "naukri", "nokri", "bhagya", "bhavishya",
    "jeevan", "paisa", "paise", "karunga", "karungi", "batao", "bataye", "chal", "rahi",
    "raha", "milegi", "milega", "hogaa", "pyaar", "pyar", "ladka", "ladki", "kundali",
    "kaisa", "kaun", "dosh", "samay", "padhai", "parivar", "videsh", "jaane", "yog",
}

ENGLISH_ONLY_COMMON = {
    "when", "will", "what", "how", "why", "where", "which", "who", "my", "your",
    "marriage", "married", "career", "job", "business", "finance", "money", "wealth",
    "future", "chart", "horoscope", "kundli", "planet", "planets", "house", "houses",
    "please", "tell", "explain", "about", "analyze", "analysis", "education", "study",
    "abroad", "foreign", "love", "arranged", "compatibility", "partner", "spouse",
    "remedy", "remedies", "mantra", "dasha", "yoga", "dosha", "should", "could", "would",
    "is", "are", "the", "and", "or", "in", "of", "for", "with", "this", "that", "me",
}

TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "marriage": [
        "biye", "shaadi", "shadi", "vivah", "marriage", "marry", "married", "spouse",
        "wife", "husband", "love marriage", "arranged", "compatibility", "matching", "guna",
        "7th", "saptam", "বিয়ে", "বিবাহ", "জীবনসঙ্গী", "शादी", "विवाह", "जीवनसाथी",
    ],
    "love_relationship": [
        "love life", "bhalobasha", "prem", "pyaar", "pyar", "relationship", "crush",
        "breakup", "partner", "romance", "প্রেম", "ভালোবাসা", "সম্পর্ক", "प्रेम", "रिश्ता",
    ],
    "career": [
        "chakri", "job", "career", "naukri", "nokri", "work", "profession", "business",
        "byabsha", "vyapar", "govt", "government", "sarkari", "promotion", "foreign career",
        "bidesh", "videsh", "abroad", "10th", "dasham", "চাকরি", "ক্যারিয়ার", "ব্যবসা", "বিদেশ", "नौकरी", "करियर", "व्यापार", "विदेश",
    ],
    "education": [
        "porashona", "study", "education", "academic", "exam", "examination", "competitive",
        "degree", "college", "university", "study abroad", "padhai", "vidya", "পড়াশোনা", "শিক্ষা", "পরীক্ষা", "पढ़ाई", "शिक्षा", "परीक्षा",
    ],
    "finance": [
        "taka", "poisha", "paisa", "paise", "money", "wealth", "finance", "financial",
        "income", "salary", "savings", "property", "house", "gari", "bari", "dhana", "rich",
        "টাকা", "পয়সা", "অর্থ", "ধন", "সম্পদ", "पैसा", "धन", "संपत्ति", "आर्थिक",
    ],
    "astrology_yogas_doshas": [
        "rashi", "lagna", "ascendant", "nakshatra", "kundli", "chart", "dasha", "mahadasha",
        "antardasha", "shani", "sade sati", "mangal", "manglik", "kaal sarp", "raj yoga",
        "dhana yoga", "gajakesari", "rahu", "ketu", "dosha", "yoga", "planet", "transit",
        "রাশি", "লগ্ন", "নক্ষত্র", "কুণ্ডলী", "দশা", "মহাদশা", "শনি", "মঙ্গল", "দোষ",
        "राशि", "लग्न", "नक्षत्र", "कुंडली", "दशा", "महादशा", "शनि", "मंगल", "दोष",
    ],
    "remedies": [
        "remedy", "remedies", "upay", "protikar", "mantra", "gemstone", "ratna", "puja",
        "prayer", "charity", "daan", "প্রতিকার", "মন্ত্র", "রত্ন", "उपाय", "मंत्र", "रत्न",
    ],
    "personal": [
        "future", "bhobisshot", "bhavishya", "bhagge", "bhaggo", "bhagya", "life", "jibon",
        "jeevan", "family", "paribar", "parivar", "travel", "spirituality", "kemon", "kaisa",
        "ভবিষ্যৎ", "ভাগ্য", "জীবন", "পরিবার", "भविष्य", "भाग्य", "जीवन", "परिवार",
    ],
}


def normalize_banglish_text(text: str) -> str:
    """Normalize informal Banglish/WhatsApp tokens into canonical forms for NLU matching."""
    lowered = text.lower()
    tokens = re.findall(r"[a-zA-Z0-9']+|[^\s\w]", lowered)
    normalized = []
    for tok in tokens:
        mapped = BANGLISH_SYNONYMS.get(tok, tok)
        normalized.append(mapped)
    return " ".join(normalized)


def detect_language(text: str) -> str:
    """
    Detect incoming message language automatically:
    returns one of:
      bengali | banglish | hindi | hinglish | mixed_bengali_english | mixed_hindi_english | english
    """
    has_bn = bool(BENGALI_SCRIPT_RE.search(text))
    has_hi = bool(DEVANAGARI_SCRIPT_RE.search(text))
    latin_words = [w.lower() for w in LATIN_WORD_RE.findall(text)]
    norm_words = [BANGLISH_SYNONYMS.get(w, w) for w in latin_words]

    en_hits = sum(1 for w in norm_words if w in ENGLISH_ONLY_COMMON)
    bn_latin_hits = sum(1 for w in norm_words if w in BANGLISH_MARKERS)
    hi_latin_hits = sum(1 for w in norm_words if w in HINGLISH_MARKERS)

    if has_bn:
        if en_hits >= 2 and len(latin_words) >= 2:
            return "mixed_bengali_english"
        return "bengali"

    if has_hi:
        if en_hits >= 2 and len(latin_words) >= 2:
            return "mixed_hindi_english"
        return "hindi"

    # Latin script disambiguation: Banglish vs Hinglish vs Mixed vs English
    if bn_latin_hits > 0 and bn_latin_hits >= hi_latin_hits:
        pure_en = [w for w in norm_words if w in ENGLISH_ONLY_COMMON and w not in BANGLISH_MARKERS]
        if len(pure_en) >= 3 and len(pure_en) >= bn_latin_hits:
            return "mixed_bengali_english"
        return "banglish"

    if hi_latin_hits > 0:
        pure_en = [w for w in norm_words if w in ENGLISH_ONLY_COMMON and w not in HINGLISH_MARKERS]
        if len(pure_en) >= 3 and len(pure_en) >= hi_latin_hits:
            return "mixed_hindi_english"
        return "hinglish"

    return "english"


def detect_topic(text: str, previous_topic: Optional[str] = None) -> Tuple[str, Dict[str, bool]]:
    """Classify astrological topic and follow-up sub-intents with conversation context carry-over."""
    norm_text = normalize_banglish_text(text)
    raw_lower = text.lower()
    combined = f"{raw_lower} {norm_text}"

    scores: Dict[str, int] = {}
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in combined)
        if score > 0:
            scores[topic] = score

    sub_intents = {
        "love_vs_arranged": any(k in combined for k in ("love", "arranged", "prem", "প্রেম", "लव")),
        "timing": any(k in combined for k in ("kobe", "kab", "when", "timing", "shomoy", "samay", "কবে", "कब")),
        "foreign": any(k in combined for k in ("bidesh", "videsh", "abroad", "foreign", "বিদেশ", "विदेश")),
        "govt_job": any(k in combined for k in ("govt", "government", "sarkari", "সরকারি", "सरकारी")),
        "spouse": any(k in combined for k in ("spouse", "partner", "wife", "husband", "meye", "chele", "ladka", "ladki", "compatibility")),
        "dasha_query": any(k in combined for k in ("dasha", "mahadasha", "antardasha", "cholche", "chal rahi", "দশা", "दशा")),
        "rashi_query": any(k in combined for k in ("rashi", "lagna", "nakshatra", "রাশি", "लग्न", "राशि")),
        "dosha_query": any(k in combined for k in ("dosh", "dosha", "mangal", "shani", "sade sati", "kaal sarp", "দোষ", "दोष")),
    }

    if scores:
        # Prefer specific domain topics over generic astrology_yogas_doshas when both match
        ordered = sorted(scores.items(), key=lambda kv: (kv[1], 0 if kv[0] == "astrology_yogas_doshas" else 1), reverse=True)
        chosen = ordered[0][0]
        # If previous topic was marriage and user asks "love marriage hobe naki arranged?", keep marriage
        if sub_intents["love_vs_arranged"] or sub_intents["spouse"]:
            chosen = "marriage"
        return chosen, sub_intents

    # Follow-up question with no explicit topic keywords (e.g., "Timing kobe?", "Bhalo hobe ki?")
    if previous_topic:
        return previous_topic, sub_intents

    return "personal", sub_intents
