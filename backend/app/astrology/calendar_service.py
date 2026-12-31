"""Personal Monthly Vedic Astrology Calendar (real Panchang + Personal Tarabala/Chandrashtama transits)."""
from __future__ import annotations

import calendar
from datetime import date, datetime, time, timezone
from typing import Any, Dict, List, Optional

from app.astrology.ephemeris import calculate_sidereal_positions, normalize_deg
from app.astrology.kundli import NAKSHATRAS, RASHIS, format_sign, get_nakshatra_info
from app.astrology.panchang import TITHI_NAMES


def generate_personal_calendar(
    year: int,
    month: int,
    latitude: float = 22.5726,
    longitude: float = 88.3639,
    timezone_name: str = "Asia/Kolkata",
    natal_moon_sign_idx: Optional[int] = None,
    natal_moon_nak_idx: Optional[int] = None,
) -> Dict[str, Any]:
    _, num_days = calendar.monthrange(year, month)
    days: List[Dict[str, Any]] = []

    for day_num in range(1, num_days + 1):
        d = date(year, month, day_num)
        # Sample at ~06:30 local equivalent UTC for daily morning lunar anchor
        ref_utc = datetime.combine(d, time(1, 0), tzinfo=timezone.utc)
        eph = calculate_sidereal_positions(ref_utc, latitude, longitude, ayanamsa="LAHIRI")
        sun_lon = float(eph["planets"]["Sun"]["longitude"])
        moon_lon = float(eph["planets"]["Moon"]["longitude"])

        diff = normalize_deg(moon_lon - sun_lon)
        tithi_idx = int(diff // 12.0) % 30
        paksha = "Shukla" if tithi_idx < 15 else "Krishna"
        tithi_num = (tithi_idx % 15) + 1
        tithi_label = f"{paksha} {TITHI_NAMES[tithi_idx]}"

        nak = get_nakshatra_info(moon_lon)
        moon_sign_idx = int(moon_lon // 30.0) % 12

        events: List[str] = []
        if tithi_num == 11:
            events.append("Ekadashi")
        elif tithi_idx == 14:
            events.append("Purnima")
        elif tithi_idx == 29:
            events.append("Amavasya")
        elif tithi_num == 13:
            events.append("Pradosh")
        elif tithi_num == 4 and paksha == "Krishna":
            events.append("Sankashti Chaturthi")

        personal_tag = "Neutral"
        if natal_moon_sign_idx is not None:
            house_from_moon = ((moon_sign_idx - natal_moon_sign_idx) % 12) + 1
            if house_from_moon == 8:
                personal_tag = "Chandrashtama (Mindful Caution)"
                events.append("Chandrashtama")
            elif house_from_moon in (1, 3, 6, 10, 11):
                personal_tag = "Favorable Moon Transit"

        if natal_moon_nak_idx is not None:
            tara = ((nak["index"] - natal_moon_nak_idx) % 27) % 9 + 1
            if tara in (2, 4, 6, 8, 9) and personal_tag == "Neutral":
                personal_tag = "Tarabala Support"

        days.append({
            "date": d.isoformat(),
            "day": day_num,
            "weekday": d.strftime("%a"),
            "tithi": tithi_label,
            "nakshatra": nak["nakshatra"],
            "moon_sign": RASHIS[moon_sign_idx]["rashi"],
            "events": events,
            "personal_status": personal_tag,
        })

    return {
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "personalized": natal_moon_sign_idx is not None,
        "days": days,
    }
