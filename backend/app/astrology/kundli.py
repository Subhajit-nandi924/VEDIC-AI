"""Real Vedic Kundli calculation: signs, nakshatras, aspects, dignities, and 7 divisional charts."""
from __future__ import annotations

import math
from datetime import date
from typing import Any, Dict, List

from app.astrology.ephemeris import (
    calculate_sidereal_positions,
    normalize_deg,
    parse_local_datetime_to_utc,
)

RASHIS = [
    {"index": 0, "rashi": "Mesh", "english": "Aries", "lord": "Mars", "element": "Fire", "quality": "Movable"},
    {"index": 1, "rashi": "Vrishabh", "english": "Taurus", "lord": "Venus", "element": "Earth", "quality": "Fixed"},
    {"index": 2, "rashi": "Mithun", "english": "Gemini", "lord": "Mercury", "element": "Air", "quality": "Dual"},
    {"index": 3, "rashi": "Karka", "english": "Cancer", "lord": "Moon", "element": "Water", "quality": "Movable"},
    {"index": 4, "rashi": "Simha", "english": "Leo", "lord": "Sun", "element": "Fire", "quality": "Fixed"},
    {"index": 5, "rashi": "Kanya", "english": "Virgo", "lord": "Mercury", "element": "Earth", "quality": "Dual"},
    {"index": 6, "rashi": "Tula", "english": "Libra", "lord": "Venus", "element": "Air", "quality": "Movable"},
    {"index": 7, "rashi": "Vrishchik", "english": "Scorpio", "lord": "Mars", "element": "Water", "quality": "Fixed"},
    {"index": 8, "rashi": "Dhanu", "english": "Sagittarius", "lord": "Jupiter", "element": "Fire", "quality": "Dual"},
    {"index": 9, "rashi": "Makar", "english": "Capricorn", "lord": "Saturn", "element": "Earth", "quality": "Movable"},
    {"index": 10, "rashi": "Kumbh", "english": "Aquarius", "lord": "Saturn", "element": "Air", "quality": "Fixed"},
    {"index": 11, "rashi": "Meen", "english": "Pisces", "lord": "Jupiter", "element": "Water", "quality": "Dual"},
]

NAKSHATRAS = [
    ("Ashwini", "Ketu"), ("Bharani", "Venus"), ("Krittika", "Sun"),
    ("Rohini", "Moon"), ("Mrigashira", "Mars"), ("Ardra", "Rahu"),
    ("Punarvasu", "Jupiter"), ("Pushya", "Saturn"), ("Ashlesha", "Mercury"),
    ("Magha", "Ketu"), ("Purva Phalguni", "Venus"), ("Uttara Phalguni", "Sun"),
    ("Hasta", "Moon"), ("Chitra", "Mars"), ("Swati", "Rahu"),
    ("Vishakha", "Jupiter"), ("Anuradha", "Saturn"), ("Jyeshtha", "Mercury"),
    ("Mula", "Ketu"), ("Purva Ashadha", "Venus"), ("Uttara Ashadha", "Sun"),
    ("Shravana", "Moon"), ("Dhanishta", "Mars"), ("Shatabhisha", "Rahu"),
    ("Purva Bhadrapada", "Jupiter"), ("Uttara Bhadrapada", "Saturn"), ("Revati", "Mercury"),
]

# Parashari Exaltation & Debilitation sign indices (0..11)
EXALTATION_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6, "Rahu": 1, "Ketu": 7}
DEBILITATION_SIGN = {"Sun": 6, "Moon": 7, "Mars": 3, "Mercury": 11, "Jupiter": 9, "Venus": 5, "Saturn": 0, "Rahu": 7, "Ketu": 1}
OWN_SIGNS = {
    "Sun": [4],
    "Moon": [3],
    "Mars": [0, 7],
    "Mercury": [2, 5],
    "Jupiter": [8, 11],
    "Venus": [1, 6],
    "Saturn": [9, 10],
    "Rahu": [10],
    "Ketu": [7],
}

NATURAL_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
    "Rahu": {"Mercury", "Venus", "Saturn"},
    "Ketu": {"Mars", "Jupiter", "Venus"},
}
NATURAL_ENEMIES = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
    "Rahu": {"Sun", "Moon", "Mars"},
    "Ketu": {"Sun", "Moon"},
}

SPECIAL_ASPECT_OFFSETS = {
    "Sun": [7],
    "Moon": [7],
    "Mercury": [7],
    "Venus": [7],
    "Mars": [4, 7, 8],
    "Jupiter": [5, 7, 9],
    "Saturn": [3, 7, 10],
    "Rahu": [5, 7, 9],
    "Ketu": [5, 7, 9],
}


def format_sign(sign_index: int) -> str:
    r = RASHIS[sign_index % 12]
    return f"{r['rashi']} ({r['english']})"


def get_nakshatra_info(longitude: float) -> Dict[str, Any]:
    lon = normalize_deg(longitude)
    span = 360.0 / 27.0  # 13.333333...
    nak_idx = int(lon // span) % 27
    deg_in_nak = lon - nak_idx * span
    pada = int(deg_in_nak // (span / 4.0)) + 1
    pada = max(1, min(4, pada))
    name, lord = NAKSHATRAS[nak_idx]
    return {
        "index": nak_idx,
        "nakshatra": name,
        "pada": pada,
        "lord": lord,
        "fraction_elapsed": deg_in_nak / span,
    }


def get_planet_dignity(planet: str, sign_index: int) -> str:
    if EXALTATION_SIGN.get(planet) == sign_index:
        return "Exalted"
    if DEBILITATION_SIGN.get(planet) == sign_index:
        return "Debilitated"
    if sign_index in OWN_SIGNS.get(planet, []):
        return "Own Sign"
    sign_lord = RASHIS[sign_index]["lord"]
    if sign_lord in NATURAL_FRIENDS.get(planet, set()):
        return "Friendly"
    if sign_lord in NATURAL_ENEMIES.get(planet, set()):
        return "Enemy"
    return "Neutral"


def divisional_sign_index(longitude: float, division: int) -> int:
    """Calculate Parashari Varga (divisional chart) sign index (0..11) for D1, D7, D9, D10, D12."""
    lon = normalize_deg(longitude)
    sign_idx = int(lon // 30.0) % 12
    deg_in_sign = lon % 30.0

    if division == 1:
        return sign_idx

    part_size = 30.0 / division
    part = min(division - 1, int(deg_in_sign // part_size))

    if division == 9:  # Navamsa
        element_start = (sign_idx % 4) * 3
        # Fire(0,4,8)->0(Aries), Earth(1,5,9)->9(Cap), Air(2,6,10)->6(Libra), Water(3,7,11)->3(Cancer)
        navamsa_starts = {0: 0, 1: 9, 2: 6, 3: 3}
        start = navamsa_starts[sign_idx % 4]
        return (start + part) % 12

    if division == 10:  # Dashamsa: odd starts from same sign, even starts from 9th from itself
        is_odd = (sign_idx % 2 == 0)  # Aries index 0 is 1st (odd) sign
        start = sign_idx if is_odd else (sign_idx + 8) % 12
        return (start + part) % 12

    if division == 7:  # Saptamsa: odd starts from same sign, even starts from 7th from itself
        is_odd = (sign_idx % 2 == 0)
        start = sign_idx if is_odd else (sign_idx + 6) % 12
        return (start + part) % 12

    if division == 12:  # Dwadashamsa: starts from same sign
        return (sign_idx + part) % 12

    return (sign_idx + part) % 12


def _build_chart_from_sign_map(lagna_sign_idx: int, planet_sign_map: Dict[str, int], planet_meta: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    houses = []
    for h in range(1, 13):
        s_idx = (lagna_sign_idx + h - 1) % 12
        r = RASHIS[s_idx]
        occupants = []
        for p_name, p_s_idx in planet_sign_map.items():
            if p_s_idx == s_idx:
                meta = planet_meta[p_name]
                occupants.append({
                    "planet": p_name,
                    "degree_in_sign": round(meta["degree_in_sign"], 2),
                    "is_retrograde": meta["is_retrograde"],
                    "nakshatra": meta["nakshatra"],
                    "pada": meta["pada"],
                })
        houses.append({
            "house": h,
            "sign_index": s_idx,
            "sign": format_sign(s_idx),
            "rashi": r["rashi"],
            "english": r["english"],
            "lord": r["lord"],
            "planets": occupants,
        })
    return {
        "ascendant_sign_index": lagna_sign_idx,
        "ascendant_sign": format_sign(lagna_sign_idx),
        "houses": houses,
    }


def _build_bhava_chart(asc_lon: float, planet_longitudes: Dict[str, float], planet_meta: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Equal-house Bhava Chalit chart where each house spans [cusp - 15°, cusp + 15°]."""
    lagna_sign_idx = int(asc_lon // 30.0) % 12
    cusps = [normalize_deg(asc_lon + (h - 1) * 30.0) for h in range(1, 13)]
    house_planets: Dict[int, List[Dict[str, Any]]] = {h: [] for h in range(1, 13)}

    for p_name, p_lon in planet_longitudes.items():
        # Distance forward from cusp 1 midpoint start (asc_lon - 15°)
        rel = normalize_deg(p_lon - (asc_lon - 15.0))
        bhava_house = (int(rel // 30.0) % 12) + 1
        meta = planet_meta[p_name]
        house_planets[bhava_house].append({
            "planet": p_name,
            "degree_in_sign": round(meta["degree_in_sign"], 2),
            "is_retrograde": meta["is_retrograde"],
            "nakshatra": meta["nakshatra"],
            "pada": meta["pada"],
        })

    houses = []
    for h in range(1, 13):
        cusp_lon = cusps[h - 1]
        s_idx = int(cusp_lon // 30.0) % 12
        houses.append({
            "house": h,
            "cusp_longitude": round(cusp_lon, 2),
            "sign_index": s_idx,
            "sign": format_sign(s_idx),
            "rashi": RASHIS[s_idx]["rashi"],
            "english": RASHIS[s_idx]["english"],
            "lord": RASHIS[s_idx]["lord"],
            "planets": house_planets[h],
        })
    return {
        "ascendant_sign_index": lagna_sign_idx,
        "ascendant_sign": format_sign(lagna_sign_idx),
        "ascendant_degree": round(asc_lon % 30.0, 2),
        "houses": houses,
    }


def generate_full_kundli(
    full_name: str,
    dob: date,
    time_of_birth: str,
    latitude: float,
    longitude: float,
    timezone_name: str,
    ayanamsa: str = "LAHIRI",
) -> Dict[str, Any]:
    """Compute complete real Sidereal Vedic Kundli with 7 charts, houses, aspects, lords."""
    dt_utc = parse_local_datetime_to_utc(dob, time_of_birth, timezone_name)
    eph = calculate_sidereal_positions(dt_utc, latitude, longitude, ayanamsa=ayanamsa)

    asc_lon = float(eph["ascendant_longitude"])
    asc_sign_idx = int(asc_lon // 30.0) % 12
    asc_deg_in_sign = asc_lon % 30.0
    asc_nak = get_nakshatra_info(asc_lon)

    planet_records: List[Dict[str, Any]] = []
    planet_meta: Dict[str, Dict[str, Any]] = {}
    planet_lons: Dict[str, float] = {}
    d1_signs: Dict[str, int] = {}

    for p_name, p_data in eph["planets"].items():
        lon = float(p_data["longitude"])
        sign_idx = int(lon // 30.0) % 12
        deg_in_sign = lon % 30.0
        house_num = ((sign_idx - asc_sign_idx) % 12) + 1
        nak = get_nakshatra_info(lon)
        dignity = get_planet_dignity(p_name, sign_idx)

        planet_lons[p_name] = lon
        d1_signs[p_name] = sign_idx
        meta = {
            "planet_name": p_name,
            "longitude": round(lon, 4),
            "sign_index": sign_idx,
            "sign": format_sign(sign_idx),
            "rashi": RASHIS[sign_idx]["rashi"],
            "english_sign": RASHIS[sign_idx]["english"],
            "degree_in_sign": round(deg_in_sign, 4),
            "house": house_num,
            "nakshatra": nak["nakshatra"],
            "nakshatra_pada": nak["pada"],
            "pada": nak["pada"],
            "nakshatra_lord": nak["lord"],
            "is_retrograde": bool(p_data["is_retrograde"]),
            "speed": float(p_data["speed"]),
            "dignity": dignity,
        }
        planet_meta[p_name] = meta

    # Compute Graha Drishti (planetary aspects on houses and other planets)
    for p_name, meta in planet_meta.items():
        h_from = meta["house"]
        offsets = SPECIAL_ASPECT_OFFSETS.get(p_name, [7])
        aspected_houses = [((h_from - 1 + (off - 1)) % 12) + 1 for off in offsets]
        aspected_planets = [
            other_name
            for other_name, other_meta in planet_meta.items()
            if other_name != p_name and other_meta["house"] in aspected_houses
        ]
        meta["aspects"] = {
            "houses": aspected_houses,
            "planets": aspected_planets,
        }
        planet_records.append(meta)

    moon_meta = planet_meta["Moon"]
    sun_meta = planet_meta["Sun"]

    # House Lords summary (1..12)
    house_lords = []
    for h in range(1, 13):
        s_idx = (asc_sign_idx + h - 1) % 12
        lord = RASHIS[s_idx]["lord"]
        lord_house = planet_meta[lord]["house"]
        occupants = [p["planet_name"] for p in planet_records if p["house"] == h]
        house_lords.append({
            "house": h,
            "sign": format_sign(s_idx),
            "rashi": RASHIS[s_idx]["rashi"],
            "lord": lord,
            "lord_placed_in_house": lord_house,
            "lord_placed_in_sign": planet_meta[lord]["sign"],
            "occupants": occupants,
        })

    # Generate all 7 required charts
    d1_chart = _build_chart_from_sign_map(asc_sign_idx, d1_signs, planet_meta)
    d9_lagna = divisional_sign_index(asc_lon, 9)
    d9_signs = {p: divisional_sign_index(lon, 9) for p, lon in planet_lons.items()}
    d9_chart = _build_chart_from_sign_map(d9_lagna, d9_signs, planet_meta)

    d10_lagna = divisional_sign_index(asc_lon, 10)
    d10_signs = {p: divisional_sign_index(lon, 10) for p, lon in planet_lons.items()}
    d10_chart = _build_chart_from_sign_map(d10_lagna, d10_signs, planet_meta)

    d7_lagna = divisional_sign_index(asc_lon, 7)
    d7_signs = {p: divisional_sign_index(lon, 7) for p, lon in planet_lons.items()}
    d7_chart = _build_chart_from_sign_map(d7_lagna, d7_signs, planet_meta)

    d12_lagna = divisional_sign_index(asc_lon, 12)
    d12_signs = {p: divisional_sign_index(lon, 12) for p, lon in planet_lons.items()}
    d12_chart = _build_chart_from_sign_map(d12_lagna, d12_signs, planet_meta)

    moon_chart = _build_chart_from_sign_map(moon_meta["sign_index"], d1_signs, planet_meta)
    bhava_chart = _build_bhava_chart(asc_lon, planet_lons, planet_meta)

    return {
        "full_name": full_name,
        "engine": eph["engine"],
        "ayanamsa": eph["ayanamsa"],
        "ayanamsa_value": eph["ayanamsa_value"],
        "julian_day": eph["julian_day"],
        "utc_timestamp": dt_utc.isoformat(),
        "ascendant": {
            "sign_index": asc_sign_idx,
            "sign": format_sign(asc_sign_idx),
            "rashi": RASHIS[asc_sign_idx]["rashi"],
            "degree": round(asc_deg_in_sign, 4),
            "longitude": round(asc_lon, 4),
            "nakshatra": asc_nak["nakshatra"],
            "pada": asc_nak["pada"],
            "lord": RASHIS[asc_sign_idx]["lord"],
        },
        "moon_sign": moon_meta["sign"],
        "moon_rashi": moon_meta["rashi"],
        "moon_sign_index": moon_meta["sign_index"],
        "moon_longitude": moon_meta["longitude"],
        "moon_nakshatra": moon_meta["nakshatra"],
        "moon_pada": moon_meta["nakshatra_pada"],
        "sun_sign": sun_meta["sign"],
        "sun_rashi": sun_meta["rashi"],
        "planets": planet_records,
        "house_lords": house_lords,
        "charts": {
            "D1": {"title": "D1 – Rashi (Birth Chart)", **d1_chart},
            "D9": {"title": "D9 – Navamsa Chart", **d9_chart},
            "D10": {"title": "D10 – Dashamsa (Career Chart)", **d10_chart},
            "D7": {"title": "D7 – Saptamsa Chart", **d7_chart},
            "D12": {"title": "D12 – Dwadashamsa Chart", **d12_chart},
            "Moon": {"title": "Chandra Kundli (Moon Chart)", **moon_chart},
            "Bhava": {"title": "Bhava Chalit Chart", **bhava_chart},
        },
    }
