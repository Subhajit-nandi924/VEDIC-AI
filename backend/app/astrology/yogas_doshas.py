"""Vedic Yoga & Dosha analyzer grounded in real D1 planetary & transit positions."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

from app.astrology.ephemeris import calculate_sidereal_positions, normalize_deg
from app.astrology.kundli import format_sign


def _planets_connected(p1: Dict[str, Any], p2: Dict[str, Any]) -> bool:
    """True if two planets are conjunct, mutually aspecting, or exchanging signs."""
    if p1["house"] == p2["house"]:
        return True
    p1_aspects = p1.get("aspects", {}).get("houses", [])
    p2_aspects = p2.get("aspects", {}).get("houses", [])
    if p2["house"] in p1_aspects or p1["house"] in p2_aspects:
        return True
    return False


def analyze_yogas_and_doshas(kundli: Dict[str, Any], reference_now: datetime | None = None) -> Dict[str, Any]:
    """Evaluate classical Parashari Yogas, Doshas, and live Saturn Sade Sati."""
    planets = {p["planet_name"]: p for p in kundli["planets"]}
    house_lords = {h["house"]: h["lord"] for h in kundli["house_lords"]}
    moon_sign_idx = kundli["moon_sign_index"]

    yogas: List[Dict[str, Any]] = []
    doshas: List[Dict[str, Any]] = []

    # 1. Gajakesari Yoga: Jupiter in Kendra (1, 4, 7, 10) from Moon
    jup_from_moon = ((planets["Jupiter"]["sign_index"] - moon_sign_idx) % 12) + 1
    if jup_from_moon in (1, 4, 7, 10):
        strength = "Strong" if planets["Jupiter"]["dignity"] in ("Exalted", "Own Sign", "Friendly") else "Moderate"
        yogas.append({
            "name": "Gajakesari Yoga",
            "present": True,
            "strength": strength,
            "explanation": f"Jupiter is placed in the {jup_from_moon}th Kendra from Natal Moon ({kundli['moon_sign']}), traditionally associated with wisdom, respect, and steady growth.",
        })
    else:
        yogas.append({
            "name": "Gajakesari Yoga",
            "present": False,
            "strength": "Absent",
            "explanation": f"Jupiter sits in the {jup_from_moon}th house from Moon rather than a Kendra (1, 4, 7, 10).",
        })

    # 2. Budhaditya Yoga: Sun and Mercury in the same sign/house
    if planets["Sun"]["house"] == planets["Mercury"]["house"]:
        yogas.append({
            "name": "Budhaditya Yoga",
            "present": True,
            "strength": "Active",
            "explanation": f"Sun and Mercury occupy House {planets['Sun']['house']} ({planets['Sun']['sign']}), traditionally supporting analytical intellect and communication.",
        })

    # 3. Raj Yoga: Relationship between Kendra lords (1,4,7,10) and Trikona lords (1,5,9)
    kendra_lords = {house_lords[h] for h in (1, 4, 7, 10)}
    trikona_lords = {house_lords[h] for h in (1, 5, 9)}
    raj_pairs = []
    for kl in kendra_lords:
        for tl in trikona_lords:
            if kl == tl:
                # Yogakaraka planet owning both Kendra and Trikona
                raj_pairs.append(f"{kl} (Yogakaraka)")
            elif _planets_connected(planets[kl], planets[tl]):
                raj_pairs.append(f"{kl} + {tl}")
    raj_pairs = sorted(set(raj_pairs))
    yogas.append({
        "name": "Raj Yoga",
        "present": len(raj_pairs) > 0,
        "strength": "Prominent" if len(raj_pairs) >= 2 else ("Present" if raj_pairs else "Absent"),
        "explanation": (
            f"Kendra-Trikona connection formed via {', '.join(raj_pairs[:4])}."
            if raj_pairs
            else "No direct Kendra-Trikona lord conjunction or aspect detected in D1."
        ),
    })

    # 4. Dhana Yoga: Connection between wealth lords (2, 11) and Trikona/Lagna lords (1, 5, 9)
    wealth_lords = {house_lords[h] for h in (2, 11)}
    dhana_pairs = []
    for wl in wealth_lords:
        for tl in trikona_lords:
            if wl == tl or _planets_connected(planets[wl], planets[tl]):
                dhana_pairs.append(f"{wl} & {tl}" if wl != tl else f"{wl} (2/11 & Trikona lord)")
    dhana_pairs = sorted(set(dhana_pairs))
    yogas.append({
        "name": "Dhana Yoga",
        "present": len(dhana_pairs) > 0,
        "strength": "Present" if dhana_pairs else "Absent",
        "explanation": (
            f"Wealth-house connection formed via {', '.join(dhana_pairs[:4])}."
            if dhana_pairs
            else "No direct conjunction/aspect between 2nd/11th lords and Trikona lords."
        ),
    })

    # 5. Mangal Dosha (Kuja Dosha): Mars in 1, 2, 4, 7, 8, 12 from Lagna or Moon
    mars = planets["Mars"]
    mars_h_lagna = mars["house"]
    mars_h_moon = ((mars["sign_index"] - moon_sign_idx) % 12) + 1
    lagna_manglik = mars_h_lagna in (1, 2, 4, 7, 8, 12)
    moon_manglik = mars_h_moon in (1, 2, 4, 7, 8, 12)
    cancellations = []
    if mars["dignity"] in ("Own Sign", "Exalted"):
        cancellations.append(f"Mars is {mars['dignity']} in {mars['sign']}")
    if mars["planet_name"] in planets["Jupiter"]["aspects"]["planets"] or mars["house"] == planets["Jupiter"]["house"]:
        cancellations.append("Jupiter aspects or conjoins Mars")
    if mars_h_lagna == 2 and mars["sign_index"] in (2, 5):
        cancellations.append("Mars in Gemini/Virgo in 2nd house reduces intensity")

    mangal_present = lagna_manglik or moon_manglik
    if not mangal_present:
        mangal_severity = "None"
    elif cancellations:
        mangal_severity = "Cancelled / Mild"
    elif mars_h_lagna in (1, 7, 8):
        mangal_severity = "High"
    else:
        mangal_severity = "Moderate"

    doshas.append({
        "name": "Mangal Dosha",
        "present": mangal_present,
        "severity": mangal_severity,
        "mars_house_lagna": mars_h_lagna,
        "mars_house_moon": mars_h_moon,
        "cancellations": cancellations,
        "explanation": (
            f"Mars is in House {mars_h_lagna} from Lagna and House {mars_h_moon} from Moon."
            + (f" Mitigations: {'; '.join(cancellations)}." if cancellations else "")
        ),
    })

    # 6. Kaal Sarp Dosha: All 7 classical planets hemmed between Rahu and Ketu
    rahu_lon = planets["Rahu"]["longitude"]
    ketu_lon = planets["Ketu"]["longitude"]
    classical = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    # Arc from Rahu forward to Ketu is 180 deg; check if all 7 lie in [Rahu, Ketu] or [Ketu, Rahu]
    all_rahu_to_ketu = all(normalize_deg(planets[p]["longitude"] - rahu_lon) <= 180.0 for p in classical)
    all_ketu_to_rahu = all(normalize_deg(planets[p]["longitude"] - ketu_lon) <= 180.0 for p in classical)
    kaal_sarp_present = all_rahu_to_ketu or all_ketu_to_rahu
    doshas.append({
        "name": "Kaal Sarp Dosha",
        "present": kaal_sarp_present,
        "severity": "Present" if kaal_sarp_present else "None",
        "explanation": (
            "All seven classical planets fall on one side of the Rahu–Ketu nodal axis."
            if kaal_sarp_present
            else "Planets are distributed across both sides of the Rahu–Ketu axis; Kaal Sarp Dosha is not formed."
        ),
    })

    # 7. Shani Dosha & Live Sade Sati check using today's real Saturn transit
    now_utc = reference_now or datetime.now(timezone.utc)
    if now_utc.tzinfo is None:
        now_utc = now_utc.replace(tzinfo=timezone.utc)
    transit_eph = calculate_sidereal_positions(now_utc, 28.6139, 77.2090, ayanamsa=kundli["ayanamsa"])
    transit_saturn_lon = float(transit_eph["planets"]["Saturn"]["longitude"])
    transit_saturn_sign = int(transit_saturn_lon // 30.0) % 12
    saturn_from_moon = ((transit_saturn_sign - moon_sign_idx) % 12) + 1

    if saturn_from_moon == 12:
        sade_sati_phase = "Rising Phase (1st Dhaiya)"
        sade_sati_active = True
    elif saturn_from_moon == 1:
        sade_sati_phase = "Peak Phase (2nd Dhaiya)"
        sade_sati_active = True
    elif saturn_from_moon == 2:
        sade_sati_phase = "Setting Phase (3rd Dhaiya)"
        sade_sati_active = True
    elif saturn_from_moon in (4, 8):
        sade_sati_phase = f"Kantaka / Ashtama Shani Dhaiya ({saturn_from_moon}th from Moon)"
        sade_sati_active = True
    else:
        sade_sati_phase = "Not Active"
        sade_sati_active = False

    natal_saturn = planets["Saturn"]
    shani_dosha_note = (
        f"Natal Saturn is in House {natal_saturn['house']} ({natal_saturn['sign']}, {natal_saturn['dignity']}). "
        f"Current transit Saturn is in {format_sign(transit_saturn_sign)} ({saturn_from_moon}th from Natal Moon)."
    )
    doshas.append({
        "name": "Shani Dosha / Sade Sati",
        "present": sade_sati_active or natal_saturn["dignity"] == "Debilitated",
        "severity": sade_sati_phase if sade_sati_active else ("Mild Natal" if natal_saturn["dignity"] == "Debilitated" else "None"),
        "sade_sati_active": sade_sati_active,
        "sade_sati_phase": sade_sati_phase,
        "transit_saturn_sign": format_sign(transit_saturn_sign),
        "explanation": shani_dosha_note,
    })

    return {
        "yogas": yogas,
        "doshas": doshas,
        "sade_sati": {
            "active": sade_sati_active,
            "phase": sade_sati_phase,
            "transit_saturn_sign": format_sign(transit_saturn_sign),
            "house_from_moon": saturn_from_moon,
        },
    }
