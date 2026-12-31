"""Traditional Vedic Astrology Remedies & Educational Gemstone Reference (Non-Medical / Non-Financial)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

PLANET_REMEDIES: Dict[str, Dict[str, Any]] = {
    "Sun": {
        "planet": "Sun (Surya)",
        "mantra": "Om Suryaya Namaha (108 times at sunrise)",
        "prayer": "Aditya Hridayam recitation on Sundays",
        "charity": "Donate wheat, jaggery, or copper items on Sunday morning to those in need",
        "spiritual_practice": "Offer water (Surya Arghya) in a clean copper vessel at dawn with gratitude",
        "lifestyle": "Maintain consistent early-morning routines, humility toward elders/mentors, and sunlit walks",
        "gemstone_info": "Traditional reference associates Ruby (Manik) with Surya; consult a qualified gemologist and avoid treating gemstones as guaranteed cures.",
    },
    "Moon": {
        "planet": "Moon (Chandra)",
        "mantra": "Om Som Somaya Namaha",
        "prayer": "Chandra Stotram or Shiva Panchakshari mantra on Mondays",
        "charity": "Donate white rice, milk, or clean water on Mondays",
        "spiritual_practice": "Evening mindfulness, pranayama breathing, and gratitude toward one's mother and caregivers",
        "lifestyle": "Prioritize restorative sleep, hydration, calm emotional boundaries, and journaling",
        "gemstone_info": "Traditional reference associates Pearl (Moti) with Chandra; informational only and never a substitute for mental or medical care.",
    },
    "Mars": {
        "planet": "Mars (Mangal)",
        "mantra": "Om Angarakaya Namaha",
        "prayer": "Hanuman Chalisa recitation on Tuesdays",
        "charity": "Donate red lentils (masoor dal) or support community kitchens on Tuesdays",
        "spiritual_practice": "Channel fiery energy into seva (selfless service) and patience practices",
        "lifestyle": "Regular physical exercise, constructive conflict resolution, and avoiding impulsive decisions",
        "gemstone_info": "Traditional reference associates Red Coral (Moonga) with Mangal; informational reference only.",
    },
    "Mercury": {
        "planet": "Mercury (Budha)",
        "mantra": "Om Budhaya Namaha",
        "prayer": "Vishnu Sahasranama or Saraswati Vandana on Wednesdays",
        "charity": "Donate green vegetables, stationery, or books to students on Wednesdays",
        "spiritual_practice": "Truthful, calm speech and daily study or reflection",
        "lifestyle": "Organize finances carefully, maintain clear written agreements, and practice lifelong learning",
        "gemstone_info": "Traditional reference associates Emerald (Panna) with Budha; informational only.",
    },
    "Jupiter": {
        "planet": "Jupiter (Guru / Brihaspati)",
        "mantra": "Om Brihaspataye Namaha",
        "prayer": "Guru Stotram or Dakshinamurthy meditation on Thursdays",
        "charity": "Donate turmeric, yellow lentils, or educational support on Thursdays",
        "spiritual_practice": "Respect teachers, cultivate ethical generosity, and study classical wisdom",
        "lifestyle": "Lead with integrity, mentor others, and maintain balanced optimism",
        "gemstone_info": "Traditional reference associates Yellow Sapphire (Pukhraj) with Guru; informational only.",
    },
    "Venus": {
        "planet": "Venus (Shukra)",
        "mantra": "Om Shukraya Namaha",
        "prayer": "Shri Suktam or Mahalakshmi Ashtakam on Fridays",
        "charity": "Donate white clothing, rice, or support arts/women's welfare on Fridays",
        "spiritual_practice": "Gratitude, harmonious family conduct, and appreciation of sacred arts",
        "lifestyle": "Cultivate respectful partnerships, cleanliness, and mindful financial balance",
        "gemstone_info": "Traditional reference associates Diamond or White Zircon with Shukra; informational only.",
    },
    "Saturn": {
        "planet": "Saturn (Shani)",
        "mantra": "Om Sham Shanicharaya Namaha",
        "prayer": "Shani Chalisa or Hanuman Chalisa on Saturdays",
        "charity": "Serve the elderly, donate black sesame seeds, blankets, or food to laborers on Saturdays",
        "spiritual_practice": "Patience, humility, ethical responsibility, and lighting a sesame-oil lamp on Saturday evenings",
        "lifestyle": "Honor commitments diligently, keep disciplined schedules, and avoid shortcuts",
        "gemstone_info": "Traditional reference associates Blue Sapphire (Neelam) with Shani; traditional texts strictly caution against unverified wear.",
    },
    "Rahu": {
        "planet": "Rahu (North Lunar Node)",
        "mantra": "Om Rahave Namaha",
        "prayer": "Durga Chalisa or Goddess Saraswati prayer",
        "charity": "Feed birds or donate essentials to underserved communities without publicity",
        "spiritual_practice": "Grounding meditation and discernment between illusion and reality",
        "lifestyle": "Maintain transparency, verify facts before major commitments, and limit digital overstimulation",
        "gemstone_info": "Traditional reference associates Hessonite (Gomed) with Rahu; informational only.",
    },
    "Ketu": {
        "planet": "Ketu (South Lunar Node)",
        "mantra": "Om Ketave Namaha",
        "prayer": "Ganesha Atharvashirsha or meditation",
        "charity": "Feed stray dogs or donate blankets to charitable shelters",
        "spiritual_practice": "Silent meditation, letting go of attachment, and selfless compassion",
        "lifestyle": "Balance spiritual solitude with grounded everyday responsibilities",
        "gemstone_info": "Traditional reference associates Cat's Eye (Lehsunia) with Ketu; informational only.",
    },
}


def get_remedies_guidance(
    current_mahadasha: Optional[str] = None,
    doshas: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    recommended_planets: List[str] = []
    if current_mahadasha and current_mahadasha in PLANET_REMEDIES:
        recommended_planets.append(current_mahadasha)
    if doshas:
        for d in doshas:
            if d.get("present"):
                name = d.get("name", "")
                if "Mangal" in name and "Mars" not in recommended_planets:
                    recommended_planets.append("Mars")
                if "Shani" in name and "Saturn" not in recommended_planets:
                    recommended_planets.append("Saturn")
                if "Kaal Sarp" in name:
                    if "Rahu" not in recommended_planets:
                        recommended_planets.append("Rahu")
                    if "Ketu" not in recommended_planets:
                        recommended_planets.append("Ketu")

    return {
        "disclaimer": (
            "Traditional Remedies Notice: Mantras, prayers, charitable practices, and gemstone notes belong to "
            "traditional Hindu/Vedic cultural and spiritual belief systems. They are NOT guaranteed solutions and must "
            "never replace licensed medical, psychological, legal, or financial professional advice."
        ),
        "personalized_focus_planets": recommended_planets,
        "remedies": list(PLANET_REMEDIES.values()),
    }
