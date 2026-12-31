"""Transit-based Rashi Horoscope engine for all 12 Rashis across Daily, Tomorrow, Weekly, Monthly, and Yearly periods."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, List

from app.astrology.ephemeris import calculate_sidereal_positions
from app.astrology.kundli import RASHIS, format_sign

PERIOD_OFFSETS = {
    "daily": 0,
    "tomorrow": 1,
    "weekly": 3,
    "monthly": 15,
    "yearly": 90,
}

# Traditional Gochar (transit) house nature from Natal Moon Rashi
FAVORABLE_HOUSES = {
    "Sun": {3, 6, 10, 11},
    "Moon": {1, 3, 6, 7, 10, 11},
    "Mars": {3, 6, 11},
    "Mercury": {2, 4, 6, 8, 10, 11},
    "Jupiter": {2, 5, 7, 9, 11},
    "Venus": {1, 2, 3, 4, 5, 8, 9, 11, 12},
    "Saturn": {3, 6, 11},
    "Rahu": {3, 6, 11},
    "Ketu": {3, 6, 11},
}

HOUSE_THEMES = {
    1: "self-expression, vitality, and personal initiatives",
    2: "finances, speech, and family harmony",
    3: "courage, short travel, and communication",
    4: "home, emotional peace, and domestic matters",
    5: "creativity, learning, and heartfelt connections",
    6: "work ethic, overcoming obstacles, and wellness routines",
    7: "partnerships, marriage dynamics, and collaborations",
    8: "introspection, research, and sudden transitions",
    9: "mentorship, higher study, dharma, and long journeys",
    10: "career momentum, authority, and public reputation",
    11: "gains, social networks, and long-term aspirations",
    12: "rest, contemplation, foreign connections, and expenses",
}


def calculate_horoscope(
    rashi_filter: str | None = None,
    period: str = "daily",
    reference_date: date | None = None,
) -> Dict[str, Any]:
    period_key = (period or "daily").lower()
    if period_key not in PERIOD_OFFSETS:
        period_key = "daily"

    base_date = reference_date or date.today()
    target_date = base_date + timedelta(days=PERIOD_OFFSETS[period_key])
    ref_utc = datetime.combine(target_date, time(6, 30), tzinfo=timezone.utc)
    eph = calculate_sidereal_positions(ref_utc, 28.6139, 77.2090, ayanamsa="LAHIRI")

    transits = {}
    for p_name, p_data in eph["planets"].items():
        lon = float(p_data["longitude"])
        s_idx = int(lon // 30.0) % 12
        transits[p_name] = {
            "sign_index": s_idx,
            "sign": format_sign(s_idx),
            "rashi": RASHIS[s_idx]["rashi"],
            "degree": round(lon % 30.0, 2),
            "is_retrograde": bool(p_data["is_retrograde"]),
        }

    items: List[Dict[str, Any]] = []
    for r in RASHIS:
        r_idx = r["index"]
        if rashi_filter:
            rf = rashi_filter.strip().lower()
            if rf not in (r["rashi"].lower(), r["english"].lower(), str(r_idx + 1)):
                continue

        moon_h = ((transits["Moon"]["sign_index"] - r_idx) % 12) + 1
        sun_h = ((transits["Sun"]["sign_index"] - r_idx) % 12) + 1
        jup_h = ((transits["Jupiter"]["sign_index"] - r_idx) % 12) + 1
        sat_h = ((transits["Saturn"]["sign_index"] - r_idx) % 12) + 1
        ven_h = ((transits["Venus"]["sign_index"] - r_idx) % 12) + 1
        mer_h = ((transits["Mercury"]["sign_index"] - r_idx) % 12) + 1

        favorable_count = sum(
            1
            for p, h in (("Sun", sun_h), ("Moon", moon_h), ("Jupiter", jup_h), ("Venus", ven_h), ("Mercury", mer_h), ("Saturn", sat_h))
            if h in FAVORABLE_HOUSES[p]
        )

        career_tone = (
            f"Sun in your {sun_h}th house and Saturn in your {sat_h}th house highlight {HOUSE_THEMES[sun_h]} alongside disciplined effort in {HOUSE_THEMES[sat_h]}."
        )
        love_tone = (
            f"Venus transits your {ven_h}th house while Moon activates your {moon_h}th house, placing emphasis on {HOUSE_THEMES[ven_h]}."
        )
        finance_tone = (
            f"Jupiter in your {jup_h}th house guides growth around {HOUSE_THEMES[jup_h]}; keep decisions grounded and deliberate."
        )

        sade_sati_note = ""
        if sat_h in (12, 1, 2):
            sade_sati_note = f"Note: Transit Saturn is currently in the {sat_h}th from {r['rashi']} (Sade Sati phase), encouraging patience and structured discipline."
        elif sat_h in (4, 8):
            sade_sati_note = f"Note: Transit Saturn in the {sat_h}th from {r['rashi']} favors steady planning and calm pacing."

        overview = (
            f"For {r['rashi']} ({r['english']}), the {period_key} planetary configuration features Moon in {transits['Moon']['rashi']} "
            f"({moon_h}th house), Sun in {transits['Sun']['rashi']} ({sun_h}th), and Jupiter in {transits['Jupiter']['rashi']} ({jup_h}th). "
            f"Focus revolves around {HOUSE_THEMES[moon_h]}."
        )
        if sade_sati_note:
            overview = f"{overview} {sade_sati_note}"

        items.append({
            "rashi": r["rashi"],
            "english": r["english"],
            "lord": r["lord"],
            "period": period_key,
            "target_date": target_date.isoformat(),
            "favorable_transit_count": favorable_count,
            "overview": overview,
            "career": career_tone,
            "relationships": love_tone,
            "finance": finance_tone,
            "transit_houses": {
                "Sun": sun_h,
                "Moon": moon_h,
                "Jupiter": jup_h,
                "Saturn": sat_h,
                "Venus": ven_h,
                "Mercury": mer_h,
            },
        })

    return {
        "period": period_key,
        "target_date": target_date.isoformat(),
        "distinction_notice": (
            "General Rashi horoscopes are based solely on Moon-sign planetary transits (Gochar). "
            "For personalized guidance, generate your full Kundli using exact birth date, time, and location."
        ),
        "planetary_transits": transits,
        "horoscopes": items,
    }
