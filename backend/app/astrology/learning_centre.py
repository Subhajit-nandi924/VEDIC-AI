"""Vedic Astrology Learning Centre Curriculum Content."""
from __future__ import annotations

from typing import Any, Dict, List

LEARNING_MODULES: List[Dict[str, Any]] = [
    {
        "id": "foundations",
        "category": "Core Principles",
        "title": "Sidereal vs Tropical Zodiac & Lahiri Ayanamsa",
        "banglish_summary": "Vedic astrology (Jyotisha) taroka-chitra onujayi Sidereal Zodiac byabohar kore, jekhane Lahiri Ayanamsa diye exact precession adjust kora hoy.",
        "english_summary": "Indian Vedic Astrology uses the Sidereal Zodiac anchored to fixed constellations (Spica/Chitra at 180°), differing from Western Tropical astrology by ~24° (Lahiri Ayanamsa).",
        "key_points": [
            "Ascendant (Lagna) shifts roughly every 2 hours, making exact birth time critical.",
            "Moon Sign (Janma Rashi) governs emotional tendencies, Panchang Gochar, and Ashtakoota matching.",
            "27 Nakshatras divide the 360° zodiac into 13°20' segments, each split into 4 Padas.",
        ],
    },
    {
        "id": "grahas",
        "category": "Navagraha (9 Planets)",
        "title": "The Nine Vedic Grahas & Their Significations",
        "banglish_summary": "Surya, Chandra, Mangal, Budha, Brihaspati, Shukra, Shani, Rahu o Ketu — ei 9-ti graher position o drishti jiboner bivinno dik nirdesh kore.",
        "english_summary": "Each Graha represents distinct psychological and karmic themes: Sun (soul/authority), Moon (mind), Mars (courage), Mercury (intellect), Jupiter (wisdom/grace), Venus (love/harmony), Saturn (discipline/karma), and the lunar nodes Rahu & Ketu.",
        "key_points": [
            "Every planet aspects the 7th house from itself; Mars also aspects 4th & 8th, Jupiter 5th & 9th, Saturn 3rd & 10th.",
            "Planetary dignity (Exalted, Own Sign, Friendly, Neutral, Enemy, Debilitated) shapes how smoothly a planet delivers results.",
            "Retrograde (Vakri) planets intensify internalized reflection and karmic review.",
        ],
    },
    {
        "id": "bhavas",
        "category": "12 Houses (Bhavas)",
        "title": "Understanding the 12 Houses of a Kundli",
        "banglish_summary": "1st house (Lagna), 5th (Education/Love), 7th (Marriage), 10th (Career), 2nd & 11th (Finance) — prottek house-er lord o occupant khub important.",
        "english_summary": "The 12 Bhavas govern all areas of life: 1st (self), 2nd (wealth/speech), 3rd (courage), 4th (home/mother), 5th (learning/romance), 6th (service/obstacles), 7th (marriage/partners), 8th (transformation), 9th (dharma/luck), 10th (career), 11th (gains), 12th (foreign/moksha).",
        "key_points": [
            "Kendras (1, 4, 7, 10) are pillars of action; Trikonas (1, 5, 9) are pillars of fortune and grace.",
            "Combined connections between Kendra and Trikona lords form classical Raj Yogas.",
            "Divisional charts like D9 (Navamsa for marriage/strength) and D10 (Dashamsa for career) refine D1 readings.",
        ],
    },
    {
        "id": "dasha",
        "category": "Timing Systems",
        "title": "Vimshottari Dasha & Gochar (Transits)",
        "banglish_summary": "Birth Nakshatra theke 120 bochorer Vimshottari Mahadasha-Antardasha cycle hisab hoy, ar bortoman Jupiter/Saturn transit diye timing dekha hoy.",
        "english_summary": "The 120-year Vimshottari Dasha sequence is anchored to the Moon's exact degree at birth. Mahadasha sets the major theme, Antardasha refines the sub-period, and planetary transits (Gochar) trigger events.",
        "key_points": [
            "Sequence: Ketu (7y), Venus (20y), Sun (6y), Moon (10y), Mars (7y), Rahu (18y), Jupiter (16y), Saturn (19y), Mercury (17y).",
            "Sade Sati occurs when transit Saturn moves through the 12th, 1st, and 2nd signs from Natal Moon.",
            "Astrology shows favorable/cautionary windows—never deterministic guarantees.",
        ],
    },
    {
        "id": "panchang_matching",
        "category": "Panchang & Matching",
        "title": "Panchang Limbs & 36-Guna Ashtakoota",
        "banglish_summary": "Tithi, Vara, Nakshatra, Yoga, Karana — ei 5-ti ongo niye Panchang, ebong Varna-to-Nadi 8-ti Koota diye 36 Guna Milan kora hoy.",
        "english_summary": "Panchang combines five astronomical limbs (Tithi, Vara, Nakshatra, Yoga, Karana) plus Muhurats like Abhijit & Rahu Kaal. Ashtakoota scores 8 dimensions out of 36 alongside Mangal Dosha and D9 review.",
        "key_points": [
            "18+ out of 36 Gunas is the traditional baseline threshold, always weighed with Navamsa & Dasha.",
            "Abhijit Muhurat around local solar noon is broadly auspicious; Rahu Kaal is traditionally avoided for new starts.",
        ],
    },
]


def get_learning_modules(category: str | None = None) -> Dict[str, Any]:
    if category:
        filtered = [m for m in LEARNING_MODULES if category.lower() in m["category"].lower()]
    else:
        filtered = LEARNING_MODULES
    return {"modules": filtered}
