"""Real Astronomical Shubh Muhurat, Choghadiya & Planetary Hora Calculator."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

from app.astrology.panchang import _find_rise_set, _fmt_window, calculate_panchang

# Day Choghadiya sequence offsets by weekday (Sunday=6 in Python weekday())
# Types: Udveg (Sun), Char (Venus), Labh (Mercury), Amrit (Moon), Kaal (Saturn), Shubh (Jupiter), Rog (Mars)
CHOGHADIYA_QUALITY = {
    "Amrit": "Highly Auspicious (Best)",
    "Shubh": "Auspicious (Good)",
    "Labh": "Gainful (Good for Business)",
    "Char": "Dynamic (Good for Travel)",
    "Udveg": "Cautionary (Govt/Routine only)",
    "Rog": "Avoid New Ventures",
    "Kaal": "Inauspicious (Avoid)",
}

DAY_CHOGHADIYA_START = {
    6: ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg"],      # Sunday
    0: ["Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Char", "Labh", "Amrit"],      # Monday
    1: ["Rog", "Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog"],        # Tuesday
    2: ["Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Char", "Labh"],       # Wednesday
    3: ["Shubh", "Rog", "Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh"],      # Thursday
    4: ["Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Char"],       # Friday
    5: ["Kaal", "Shubh", "Rog", "Udveg", "Char", "Labh", "Amrit", "Kaal"],       # Saturday
}

NIGHT_CHOGHADIYA_START = {
    6: ["Shubh", "Amrit", "Char", "Rog", "Kaal", "Labh", "Udveg", "Shubh"],      # Sunday
    0: ["Char", "Rog", "Kaal", "Labh", "Udveg", "Shubh", "Amrit", "Char"],       # Monday
    1: ["Kaal", "Labh", "Udveg", "Shubh", "Amrit", "Char", "Rog", "Kaal"],       # Tuesday
    2: ["Udveg", "Shubh", "Amrit", "Char", "Rog", "Kaal", "Labh", "Udveg"],      # Wednesday
    3: ["Amrit", "Char", "Rog", "Kaal", "Labh", "Udveg", "Shubh", "Amrit"],      # Thursday
    4: ["Rog", "Kaal", "Labh", "Udveg", "Shubh", "Amrit", "Char", "Rog"],        # Friday
    5: ["Labh", "Udveg", "Shubh", "Amrit", "Char", "Rog", "Kaal", "Labh"],       # Saturday
}

HORA_ORDER = ["Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars"]
DAY_LORD_HORA_INDEX = {6: 0, 0: 3, 1: 6, 2: 2, 3: 5, 4: 1, 5: 4}  # Sun, Moon, Mars, Merc, Jup, Ven, Sat

SHUBH_NAKSHATRAS = {
    "Rohini", "Mrigashira", "Pushya", "Uttara Phalguni", "Hasta", "Chitra",
    "Swati", "Anuradha", "Uttara Ashadha", "Shravana", "Dhanishta", "Uttara Bhadrapada", "Revati",
}
AVOID_TITHIS = {4, 9, 14, 30}  # Rikta Tithis & Amavasya


def calculate_shubh_muhurat(
    target_date: date,
    latitude: float,
    longitude: float,
    timezone_name: str = "Asia/Kolkata",
    city_label: str = "Kolkata, India",
) -> Dict[str, Any]:
    try:
        tz = ZoneInfo(timezone_name)
    except Exception:
        tz = ZoneInfo("UTC")

    panchang = calculate_panchang(target_date, latitude, longitude, timezone_name, city_label)
    sunrise, sunset = _find_rise_set("Sun", target_date, latitude, longitude, tz)
    next_sunrise, _ = _find_rise_set("Sun", target_date + timedelta(days=1), latitude, longitude, tz)

    if not sunrise or not sunset:
        sunrise = datetime.combine(target_date, time(6, 0), tzinfo=tz)
        sunset = datetime.combine(target_date, time(18, 0), tzinfo=tz)
    if not next_sunrise:
        next_sunrise = sunrise + timedelta(days=1)

    wd = target_date.weekday()
    day_len = sunset - sunrise
    night_len = next_sunrise - sunset

    # Brahma Muhurat: 96 minutes to 48 minutes before sunrise
    brahma = _fmt_window(sunrise - timedelta(minutes=96), sunrise - timedelta(minutes=48))
    # Godhuli Muhurat: 24 minutes around sunset
    godhuli = _fmt_window(sunset - timedelta(minutes=12), sunset + timedelta(minutes=12))

    # Day & Night Choghadiya (8 slots each)
    day_choghadiya: List[Dict[str, str]] = []
    d_slot = day_len / 8.0
    for i, name in enumerate(DAY_CHOGHADIYA_START[wd]):
        s = sunrise + d_slot * i
        e = sunrise + d_slot * (i + 1)
        day_choghadiya.append({
            "name": name,
            "time": _fmt_window(s, e),
            "quality": CHOGHADIYA_QUALITY[name],
            "auspicious": name in ("Amrit", "Shubh", "Labh", "Char"),
        })

    night_choghadiya: List[Dict[str, str]] = []
    n_slot = night_len / 8.0
    for i, name in enumerate(NIGHT_CHOGHADIYA_START[wd]):
        s = sunset + n_slot * i
        e = sunset + n_slot * (i + 1)
        night_choghadiya.append({
            "name": name,
            "time": _fmt_window(s, e),
            "quality": CHOGHADIYA_QUALITY[name],
            "auspicious": name in ("Amrit", "Shubh", "Labh", "Char"),
        })

    # Planetary Horas (first 12 daytime horas)
    horas: List[Dict[str, Any]] = []
    start_hora_idx = DAY_LORD_HORA_INDEX[wd]
    hora_len = day_len / 12.0
    for i in range(12):
        lord = HORA_ORDER[(start_hora_idx + i) % 7]
        s = sunrise + hora_len * i
        e = sunrise + hora_len * (i + 1)
        horas.append({
            "hora_number": i + 1,
            "planet": lord,
            "time": _fmt_window(s, e),
            "favorable_for": (
                "Leadership & govt work" if lord == "Sun"
                else "Travel & emotional peace" if lord == "Moon"
                else "Courage & property" if lord == "Mars"
                else "Business, study & contracts" if lord == "Mercury"
                else "Marriage, wisdom & auspicious starts" if lord == "Jupiter"
                else "Arts, relationships & purchases" if lord == "Venus"
                else "Routine discipline & long-term work"
            ),
        })

    nak_name = panchang["nakshatra"]["name"]
    tithi_num = panchang["tithi"]["number"]
    paksha = panchang["tithi"]["paksha"]
    full_tithi_num = tithi_num if "Shukla" in paksha else tithi_num + 15
    nak_ok = nak_name in SHUBH_NAKSHATRAS
    tithi_ok = full_tithi_num not in AVOID_TITHIS and tithi_num not in (4, 9, 14)

    auspicious_windows = [c["time"] + f" ({c['name']})" for c in day_choghadiya if c["name"] in ("Amrit", "Shubh", "Labh")]

    categories = [
        {
            "category": "Business & New Ventures",
            "status": "Favorable" if (tithi_ok and (nak_ok or wd in (2, 3, 4))) else "Moderate (Use Shubh/Labh Hora)",
            "best_windows": auspicious_windows[:3],
            "note": f"Nakshatra {nak_name} + {panchang['vara']['name']}; avoid Rahu Kaal ({panchang['rahu_kaal']}).",
        },
        {
            "category": "Vehicle & Property Purchase",
            "status": "Favorable" if (nak_name in ("Rohini", "Pushya", "Hasta", "Swati", "Shravana", "Revati", "Ashwini") and tithi_ok) else "Moderate",
            "best_windows": [panchang["abhijit_muhurat"]] + auspicious_windows[:2],
            "note": "Venus & Jupiter Horas and Abhijit Muhurat are traditionally preferred.",
        },
        {
            "category": "Marriage & Engagement Ceremonies",
            "status": "Auspicious Alignment" if (nak_name in ("Rohini", "Mrigashira", "Uttara Phalguni", "Hasta", "Swati", "Anuradha", "Uttara Ashadha", "Revati") and tithi_ok) else "Consult Specific Lagna & Panchang",
            "best_windows": [godhuli] + auspicious_windows[:2],
            "note": "Traditional Vivah Muhurat also verifies the bride & groom's Janma Nakshatra and Moon strength.",
        },
        {
            "category": "Griha Pravesh (Housewarming)",
            "status": "Favorable" if (nak_name in ("Rohini", "Mrigashira", "Uttara Phalguni", "Chitra", "Uttara Ashadha", "Dhanishta", "Revati") and "Shukla" in paksha and tithi_ok) else "Moderate / Check Shukla Paksha",
            "best_windows": auspicious_windows[:2],
            "note": "Shukla Paksha fixed/soft Nakshatras are traditionally favored.",
        },
    ]

    return {
        "date": target_date.isoformat(),
        "location": city_label,
        "panchang_summary": {
            "tithi": panchang["tithi"]["name"],
            "vara": panchang["vara"]["name"],
            "nakshatra": f"{nak_name} (Pada {panchang['nakshatra']['pada']})",
            "yoga": panchang["yoga"]["name"],
        },
        "key_muhurats": {
            "brahma_muhurat": brahma,
            "sunrise": panchang["sunrise"],
            "abhijit_muhurat": panchang["abhijit_muhurat"],
            "godhuli_muhurat": godhuli,
            "sunset": panchang["sunset"],
            "rahu_kaal_avoid": panchang["rahu_kaal"],
            "yamaganda_avoid": panchang["yamaganda"],
        },
        "day_choghadiya": day_choghadiya,
        "night_choghadiya": night_choghadiya,
        "planetary_horas": horas,
        "event_guidance": categories,
    }
