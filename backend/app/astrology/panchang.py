"""Real Astronomical Vedic Panchang Calculator (Tithi, Vara, Nakshatra, Yoga, Karana, Sun/Moon rise/set, Muhurats)."""
from __future__ import annotations

import math
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, Optional
from zoneinfo import ZoneInfo

from app.astrology.ephemeris import (
    DEG2RAD,
    RAD2DEG,
    calculate_sidereal_positions,
    compute_nutation_and_obliquity,
    estimate_delta_t_seconds,
    julian_day_ut,
    normalize_deg,
)
from app.astrology.kundli import get_nakshatra_info

TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Amavasya",
]

VARA_NAMES = [
    ("Ravivara (Sunday)", "Sun"),
    ("Somavara (Monday)", "Moon"),
    ("Mangalavara (Tuesday)", "Mars"),
    ("Budhavara (Wednesday)", "Mercury"),
    ("Guruvara (Thursday)", "Jupiter"),
    ("Shukravara (Friday)", "Venus"),
    ("Shanivara (Saturday)", "Saturn"),
]

NITYA_YOGAS = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
    "Sukarma", "Dhriti", "Shoola", "Ganda", "Vriddhi", "Dhruva",
    "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyan",
    "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla",
    "Brahma", "Indra", "Vaidhriti",
]

MOVABLE_KARANAS = ["Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti (Bhadra)"]

# 1/8th segment (1-indexed) of daytime for weekday python weekday() Mon=0..Sun=6
RAHU_KAAL_SLOT = {6: 8, 0: 2, 1: 7, 2: 5, 3: 6, 4: 4, 5: 3}
YAMAGANDA_SLOT = {6: 5, 0: 4, 1: 3, 2: 2, 3: 1, 4: 7, 5: 6}
GULIKA_SLOT = {6: 7, 0: 6, 1: 5, 2: 4, 3: 3, 4: 2, 5: 1}


def _sun_ra_dec(jd_ut: float) -> tuple[float, float]:
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    jd_tt = jd_ut + estimate_delta_t_seconds(year_dec) / 86400.0
    t = (jd_tt - 2451545.0) / 36525.0
    l0 = normalize_deg(280.46646 + 36000.76983 * t)
    m = normalize_deg(357.52911 + 35999.05029 * t) * DEG2RAD
    c = (1.914602 - 0.004817 * t) * math.sin(m) + 0.019993 * math.sin(2 * m)
    lam = (l0 + c - 0.00569) * DEG2RAD
    _, eps_deg, _ = compute_nutation_and_obliquity(jd_tt)
    eps = eps_deg * DEG2RAD
    ra = normalize_deg(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)) * RAD2DEG)
    dec = math.asin(math.sin(eps) * math.sin(lam)) * RAD2DEG
    return ra, dec


def _moon_ra_dec(jd_ut: float) -> tuple[float, float]:
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    jd_tt = jd_ut + estimate_delta_t_seconds(year_dec) / 86400.0
    t = (jd_tt - 2451545.0) / 36525.0
    # Ecliptic longitude & latitude (principal terms)
    lp = normalize_deg(218.3164477 + 481267.88123421 * t)
    d = normalize_deg(297.8501921 + 445267.1114034 * t) * DEG2RAD
    m = normalize_deg(357.5291092 + 35999.0502909 * t) * DEG2RAD
    mp = normalize_deg(134.9633964 + 477198.8675055 * t) * DEG2RAD
    f = normalize_deg(93.2720950 + 483202.0175233 * t) * DEG2RAD
    lon_deg = normalize_deg(
        lp
        + 6.288774 * math.sin(mp)
        + 1.274027 * math.sin(2 * d - mp)
        + 0.658314 * math.sin(2 * d)
        + 0.213618 * math.sin(2 * mp)
        - 0.185116 * math.sin(m)
        - 0.114332 * math.sin(2 * f)
    )
    lat_deg = 5.128122 * math.sin(f) + 0.280602 * math.sin(mp + f) + 0.277693 * math.sin(mp - f)
    lam = lon_deg * DEG2RAD
    beta = lat_deg * DEG2RAD
    _, eps_deg, _ = compute_nutation_and_obliquity(jd_tt)
    eps = eps_deg * DEG2RAD
    ra = normalize_deg(math.atan2(math.sin(lam) * math.cos(eps) - math.tan(beta) * math.sin(eps), math.cos(lam)) * RAD2DEG)
    dec = math.asin(math.sin(beta) * math.cos(eps) + math.cos(beta) * math.sin(eps) * math.sin(lam)) * RAD2DEG
    return ra, dec


def _altitude_deg(body: str, dt_utc: datetime, lat: float, lon: float) -> float:
    jd = julian_day_ut(dt_utc)
    ra, dec = _sun_ra_dec(jd) if body == "Sun" else _moon_ra_dec(jd)
    t = (jd - 2451545.0) / 36525.0
    gmst = normalize_deg(280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * t**2)
    lst = normalize_deg(gmst + lon)
    ha = (lst - ra) * DEG2RAD
    lat_r = lat * DEG2RAD
    dec_r = dec * DEG2RAD
    sin_h = math.sin(lat_r) * math.sin(dec_r) + math.cos(lat_r) * math.cos(dec_r) * math.cos(ha)
    return math.asin(max(-1.0, min(1.0, sin_h))) * RAD2DEG


def _find_rise_set(body: str, target_date: date, lat: float, lon: float, tz: ZoneInfo) -> tuple[Optional[datetime], Optional[datetime]]:
    """Scan local 24h day at 6-minute steps and refine horizon crossings by bisection."""
    target_alt = -0.833 if body == "Sun" else 0.125  # solar refraction vs lunar horizontal parallax - refraction
    local_midnight = datetime.combine(target_date, time(0, 0), tzinfo=tz)
    start_utc = local_midnight.astimezone(timezone.utc)

    rise_dt: Optional[datetime] = None
    set_dt: Optional[datetime] = None
    step_mins = 6
    prev_t = start_utc
    prev_alt = _altitude_deg(body, prev_t, lat, lon) - target_alt

    for m in range(step_mins, 24 * 60 + 1, step_mins):
        curr_t = start_utc + timedelta(minutes=m)
        curr_alt = _altitude_deg(body, curr_t, lat, lon) - target_alt
        if prev_alt < 0 <= curr_alt and rise_dt is None:
            lo, hi = prev_t, curr_t
            for _ in range(12):
                mid = lo + (hi - lo) / 2
                if _altitude_deg(body, mid, lat, lon) - target_alt < 0:
                    lo = mid
                else:
                    hi = mid
            rise_dt = (lo + (hi - lo) / 2).astimezone(tz)
        elif prev_alt >= 0 > curr_alt and set_dt is None:
            lo, hi = prev_t, curr_t
            for _ in range(12):
                mid = lo + (hi - lo) / 2
                if _altitude_deg(body, mid, lat, lon) - target_alt >= 0:
                    lo = mid
                else:
                    hi = mid
            set_dt = (lo + (hi - lo) / 2).astimezone(tz)
        prev_t, prev_alt = curr_t, curr_alt

    return rise_dt, set_dt


def _fmt_time(dt: Optional[datetime]) -> str:
    return dt.strftime("%I:%M %p") if dt else "N/A"


def _fmt_window(start: Optional[datetime], end: Optional[datetime]) -> str:
    if not start or not end:
        return "N/A"
    return f"{start.strftime('%I:%M %p')} – {end.strftime('%I:%M %p')}"


def _get_karana_name(half_tithi_idx: int) -> str:
    # half_tithi_idx is 0..59
    if half_tithi_idx == 0:
        return "Kimstughna"
    if half_tithi_idx == 57:
        return "Shakuni"
    if half_tithi_idx == 58:
        return "Chatushpada"
    if half_tithi_idx == 59:
        return "Naga"
    return MOVABLE_KARANAS[(half_tithi_idx - 1) % 7]


def calculate_panchang(
    target_date: date,
    latitude: float,
    longitude: float,
    timezone_name: str = "Asia/Kolkata",
    city_label: str = "Kolkata, India",
) -> Dict[str, Any]:
    """Compute genuine astronomical Panchang for a date and location."""
    try:
        tz = ZoneInfo(timezone_name)
    except Exception:
        tz = ZoneInfo("UTC")

    sunrise, sunset = _find_rise_set("Sun", target_date, latitude, longitude, tz)
    moonrise, moonset = _find_rise_set("Moon", target_date, latitude, longitude, tz)

    # Evaluate astronomical Panchang elements at local sunrise (or 06:00 local if polar)
    ref_local = sunrise or datetime.combine(target_date, time(6, 0), tzinfo=tz)
    ref_utc = ref_local.astimezone(timezone.utc)
    eph = calculate_sidereal_positions(ref_utc, latitude, longitude, ayanamsa="LAHIRI")

    sun_lon = float(eph["planets"]["Sun"]["longitude"])
    moon_lon = float(eph["planets"]["Moon"]["longitude"])

    # 1. Tithi
    diff = normalize_deg(moon_lon - sun_lon)
    tithi_idx = int(diff // 12.0) % 30
    paksha = "Shukla Paksha" if tithi_idx < 15 else "Krishna Paksha"
    tithi_name = f"{paksha} {TITHI_NAMES[tithi_idx]}"
    tithi_progress = round(((diff % 12.0) / 12.0) * 100.0, 1)

    # 2. Vara (weekday: Python Monday=0 .. Sunday=6)
    py_wd = target_date.weekday()
    vara_idx = (py_wd + 1) % 7  # Sun=0..Sat=6
    vara_name, vara_lord = VARA_NAMES[vara_idx]

    # 3. Nakshatra
    nak = get_nakshatra_info(moon_lon)

    # 4. Nitya Yoga
    yoga_sum = normalize_deg(sun_lon + moon_lon)
    yoga_span = 360.0 / 27.0
    yoga_idx = int(yoga_sum // yoga_span) % 27
    yoga_name = NITYA_YOGAS[yoga_idx]

    # 5. Karana
    half_tithi_idx = int(diff // 6.0) % 60
    karana_name = _get_karana_name(half_tithi_idx)

    # 6. Rahu Kaal, Yamaganda, Gulika Kaal, Abhijit Muhurat
    if sunrise and sunset and sunset > sunrise:
        day_len = sunset - sunrise
        eighth = day_len / 8.0

        def _slot_window(slot_1based: int) -> str:
            s = sunrise + eighth * (slot_1based - 1)
            e = sunrise + eighth * slot_1based
            return _fmt_window(s, e)

        rahu_kaal = _slot_window(RAHU_KAAL_SLOT[py_wd])
        yamaganda = _slot_window(YAMAGANDA_SLOT[py_wd])
        gulika_kaal = _slot_window(GULIKA_SLOT[py_wd])

        # Abhijit Muhurat: middle 1/15th of daytime around solar noon
        muhurat_len = day_len / 15.0
        solar_noon = sunrise + day_len / 2.0
        abhijit_muhurat = _fmt_window(solar_noon - muhurat_len / 2.0, solar_noon + muhurat_len / 2.0)
    else:
        rahu_kaal = yamaganda = gulika_kaal = abhijit_muhurat = "N/A"

    return {
        "date": target_date.isoformat(),
        "location": city_label,
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone_name,
        "tithi": {
            "name": tithi_name,
            "number": (tithi_idx % 15) + 1,
            "paksha": paksha,
            "elapsed_percent": tithi_progress,
        },
        "vara": {"name": vara_name, "lord": vara_lord},
        "nakshatra": {
            "name": nak["nakshatra"],
            "pada": nak["pada"],
            "lord": nak["lord"],
            "elapsed_percent": round(nak["fraction_elapsed"] * 100.0, 1),
        },
        "yoga": {"name": yoga_name, "number": yoga_idx + 1},
        "karana": {"name": karana_name},
        "sunrise": _fmt_time(sunrise),
        "sunset": _fmt_time(sunset),
        "moonrise": _fmt_time(moonrise),
        "moonset": _fmt_time(moonset),
        "rahu_kaal": rahu_kaal,
        "yamaganda": yamaganda,
        "gulika_kaal": gulika_kaal,
        "abhijit_muhurat": abhijit_muhurat,
        "sidereal_positions": {
            "sun_longitude": round(sun_lon, 3),
            "moon_longitude": round(moon_lon, 3),
            "ayanamsa_value": eph["ayanamsa_value"],
        },
    }
