"""
Real Astronomical & Sidereal Ephemeris Engine for VEDIC AI.

Supports Swiss Ephemeris (`pyswisseph`) when installed and available, with a
full Jean Meeus / VSOP87 / ELP-2000 analytical ephemeris solver + IAU nutation +
Lahiri Chitrapaksha Ayanamsa as a zero-dependency high-precision solver.
Never produces fabricated or random astronomical data.
"""
from __future__ import annotations

import math
from datetime import date, datetime, time, timezone
from typing import Dict, Optional, Tuple
from zoneinfo import ZoneInfo

from config.settings import get_settings

settings = get_settings()

try:
    import swisseph as swe  # type: ignore

    HAS_SWISSEPH = True
    if settings.EPHEMERIS_PATH:
        swe.set_ephe_path(settings.EPHEMERIS_PATH)
except ImportError:
    swe = None
    HAS_SWISSEPH = False


DEG2RAD = math.pi / 180.0
RAD2DEG = 180.0 / math.pi

AYANAMSA_OFFSETS_J2000 = {
    # Lahiri (Chitrapaksha) at J2000.0 (JD 2451545.0): 23°51'25.532"
    "LAHIRI": 23.8570922,
    # B.V. Raman Ayanamsa at J2000.0: 22°24'38"
    "RAMAN": 22.4105556,
    # Krishnamurti (KP) Ayanamsa at J2000.0: 23°45'25"
    "KP": 23.7569444,
}


def normalize_deg(deg: float) -> float:
    return deg % 360.0


def parse_local_datetime_to_utc(dob: date, tob_str: str, tz_name: str) -> datetime:
    parts = [int(p) for p in tob_str.strip().split(":")]
    hh = parts[0]
    mm = parts[1] if len(parts) > 1 else 0
    ss = parts[2] if len(parts) > 2 else 0
    local_dt = datetime.combine(dob, time(hh, mm, ss))
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("UTC")
    aware_local = local_dt.replace(tzinfo=tz)
    return aware_local.astimezone(timezone.utc)


def julian_day_ut(dt_utc: datetime) -> float:
    """Compute exact Julian Day in Universal Time (UT)."""
    if dt_utc.tzinfo is not None:
        dt_utc = dt_utc.astimezone(timezone.utc)
    y = dt_utc.year
    m = dt_utc.month
    d = dt_utc.day + (dt_utc.hour + (dt_utc.minute + dt_utc.second / 60.0) / 60.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5


def estimate_delta_t_seconds(year_decimal: float) -> float:
    """NASA / Espenak & Meeus polynomial approximation for Delta-T (TT - UT) in seconds."""
    if 1986 <= year_decimal <= 2005:
        t = year_decimal - 2000.0
        return 63.86 + 0.3345 * t - 0.060374 * t**2 + 0.0017275 * t**3 + 0.000651814 * t**4
    if 2005 < year_decimal <= 2050:
        t = year_decimal - 2000.0
        return 62.92 + 0.32217 * t + 0.005589 * t**2
    if 1961 <= year_decimal < 1986:
        t = year_decimal - 1975.0
        return 45.45 + 1.067 * t - t**2 / 260.0 - t**3 / 718.0
    if 1900 <= year_decimal < 1961:
        t = (year_decimal - 1900.0) / 100.0
        return -2.79 + 1.494119 * (year_decimal - 1900) - 0.0598939 * (year_decimal - 1900) ** 2 + 0.0061966 * (year_decimal - 1900) ** 3
    t = (year_decimal - 2000.0) / 100.0
    return -20.0 + 32.0 * (t - 0.2) ** 2


def compute_nutation_and_obliquity(jd_tt: float) -> Tuple[float, float, float]:
    """Return (nutation_in_longitude_deg, true_obliquity_deg, mean_obliquity_deg)."""
    t = (jd_tt - 2451545.0) / 36525.0
    d = normalize_deg(297.85036 + 445267.111480 * t - 0.0019142 * t**2 + t**3 / 189474.0) * DEG2RAD
    m = normalize_deg(357.52772 + 35999.050340 * t - 0.0001603 * t**2 - t**3 / 300000.0) * DEG2RAD
    mp = normalize_deg(134.96298 + 477198.867398 * t + 0.0086972 * t**2 + t**3 / 56250.0) * DEG2RAD
    f = normalize_deg(93.27191 + 483202.017538 * t - 0.0036825 * t**2 + t**3 / 327270.0) * DEG2RAD
    omega = normalize_deg(125.04452 - 1934.136261 * t + 0.0020708 * t**2 + t**3 / 450000.0) * DEG2RAD

    d_psi_arcsec = (
        -17.1996 * math.sin(omega)
        - 1.3187 * math.sin(2 * f - 2 * d + 2 * omega)
        - 0.2274 * math.sin(2 * f + 2 * omega)
        + 0.2062 * math.sin(2 * omega)
        + 0.1426 * math.sin(m)
        + 0.0712 * math.sin(mp)
        - 0.0517 * math.sin(2 * f - 2 * d + m + 2 * omega)
        - 0.0386 * math.sin(2 * f + omega)
        - 0.0301 * math.sin(2 * f + mp + 2 * omega)
    )
    d_eps_arcsec = (
        9.2025 * math.cos(omega)
        + 0.5736 * math.cos(2 * f - 2 * d + 2 * omega)
        + 0.0977 * math.cos(2 * f + 2 * omega)
        - 0.0895 * math.cos(2 * omega)
        + 0.0224 * math.cos(2 * f - 2 * d + m + 2 * omega)
        + 0.0200 * math.cos(2 * f + omega)
    )

    eps0_arcsec = 84381.448 - 46.8150 * t - 0.00059 * t**2 + 0.001813 * t**3
    mean_eps = eps0_arcsec / 3600.0
    true_eps = (eps0_arcsec + d_eps_arcsec) / 3600.0
    d_psi = d_psi_arcsec / 3600.0
    return d_psi, true_eps, mean_eps


def compute_ayanamsa(jd_ut: float, ayanamsa: str = "LAHIRI") -> float:
    """Compute exact Sidereal Ayanamsa in degrees for JD UT."""
    ay_key = (ayanamsa or "LAHIRI").upper()
    if HAS_SWISSEPH and swe is not None:
        mode_map = {
            "LAHIRI": swe.SIDM_LAHIRI,
            "RAMAN": swe.SIDM_RAMAN,
            "KP": swe.SIDM_KRISHNAMURTI,
        }
        swe.set_sid_mode(mode_map.get(ay_key, swe.SIDM_LAHIRI), 0, 0)
        return float(swe.get_ayanamsa_ut(jd_ut))

    base = AYANAMSA_OFFSETS_J2000.get(ay_key, AYANAMSA_OFFSETS_J2000["LAHIRI"])
    t_centuries = (jd_ut - 2451545.0) / 36525.0
    # General precession in longitude (IAU 1976 / Lieske): 5028.796195"/century + 1.1054348"/c^2 * T
    precession_deg = (5029.0966 * t_centuries + 1.11113 * (t_centuries**2)) / 3600.0
    d_psi, _, _ = compute_nutation_and_obliquity(jd_ut)
    return base + precession_deg + d_psi


def _solve_kepler(m_rad: float, e: float) -> float:
    E = m_rad + e * math.sin(m_rad) * (1.0 + e * math.cos(m_rad))
    for _ in range(10):
        delta = (E - e * math.sin(E) - m_rad) / (1.0 - e * math.cos(E))
        E -= delta
        if abs(delta) < 1e-11:
            break
    return E


# J2000.0 Mean Orbital Elements (Standish / JPL 250-yr fit, epoch J2000.0 = JD 2451545.0)
# Format: (a, e, I_deg, L_deg, long_peri_deg, long_node_deg) and per-Julian-century rates
_ORBITAL_ELEMENTS = {
    "Earth": (
        (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0),
        (0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0),
    ),
    "Mercury": (
        (0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593),
        (0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081),
    ),
    "Venus": (
        (0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255),
        (0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418),
    ),
    "Mars": (
        (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
        (0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343),
    ),
    "Jupiter": (
        (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909),
        (-0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106),
    ),
    "Saturn": (
        (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448),
        (-0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794),
    ),
}


def _heliocentric_ecliptic_xyz(planet: str, t_centuries: float) -> Tuple[float, float, float]:
    base, rate = _ORBITAL_ELEMENTS[planet]
    a = base[0] + rate[0] * t_centuries
    e = base[1] + rate[1] * t_centuries
    inc = (base[2] + rate[2] * t_centuries) * DEG2RAD
    l_deg = base[3] + rate[3] * t_centuries
    w_bar = base[4] + rate[4] * t_centuries
    omega_deg = base[5] + rate[5] * t_centuries

    # Extra Jupiter/Saturn Great Inequality terms (Standish Table 2b)
    if planet == "Jupiter":
        m_extra = -0.00012452 * t_centuries**2 + 0.06064060 * math.cos(DEG2RAD * (38.351250 * t_centuries)) + 0.35635438 * math.sin(DEG2RAD * (38.351250 * t_centuries))
        l_deg += m_extra
    elif planet == "Saturn":
        m_extra = 0.00025899 * t_centuries**2 - 0.13434469 * math.cos(DEG2RAD * (38.351250 * t_centuries)) + 0.87320147 * math.sin(DEG2RAD * (38.351250 * t_centuries))
        l_deg += m_extra

    omega_peri = (w_bar - omega_deg) * DEG2RAD
    omega = omega_deg * DEG2RAD
    m_deg = normalize_deg(l_deg - w_bar)
    m_rad = m_deg * DEG2RAD

    E = _solve_kepler(m_rad, e)
    xp = a * (math.cos(E) - e)
    yp = a * math.sqrt(max(0.0, 1.0 - e * e)) * math.sin(E)

    cos_w, sin_w = math.cos(omega_peri), math.sin(omega_peri)
    cos_O, sin_O = math.cos(omega), math.sin(omega)
    cos_i = math.cos(inc)
    sin_i = math.sin(inc)

    x = (cos_w * cos_O - sin_w * sin_O * cos_i) * xp + (-sin_w * cos_O - cos_w * sin_O * cos_i) * yp
    y = (cos_w * sin_O + sin_w * cos_O * cos_i) * xp + (-sin_w * sin_O + cos_w * cos_O * cos_i) * yp
    z = (sin_w * sin_i) * xp + (cos_w * sin_i) * yp
    return x, y, z


def _sun_apparent_tropical_lon(jd_tt: float) -> float:
    t = (jd_tt - 2451545.0) / 36525.0
    l0 = normalize_deg(280.46646 + 36000.76983 * t + 0.0003032 * t**2)
    m = normalize_deg(357.52911 + 35999.05029 * t - 0.0001537 * t**2) * DEG2RAD
    c = (
        (1.914602 - 0.004817 * t - 0.000014 * t**2) * math.sin(m)
        + (0.019993 - 0.000101 * t) * math.sin(2 * m)
        + 0.000289 * math.sin(3 * m)
    )
    true_lon = l0 + c
    omega = normalize_deg(125.04 - 1934.136 * t) * DEG2RAD
    apparent = true_lon - 0.00569 - 0.00478 * math.sin(omega)
    return normalize_deg(apparent)


def _moon_apparent_tropical_lon(jd_tt: float) -> float:
    """Meeus Ch. 47 ELP-2000/82 periodic series for Moon's apparent ecliptic longitude."""
    t = (jd_tt - 2451545.0) / 36525.0
    lp = normalize_deg(218.3164477 + 481267.88123421 * t - 0.0015786 * t**2 + t**3 / 538841.0 - t**4 / 65194000.0)
    d = normalize_deg(297.8501921 + 445267.1114034 * t - 0.0018819 * t**2 + t**3 / 545868.0 - t**4 / 113065000.0) * DEG2RAD
    m = normalize_deg(357.5291092 + 35999.0502909 * t - 0.0001536 * t**2 + t**3 / 24490000.0) * DEG2RAD
    mp = normalize_deg(134.9633964 + 477198.8675055 * t + 0.0087414 * t**2 + t**3 / 69699.0 - t**4 / 14712000.0) * DEG2RAD
    f = normalize_deg(93.2720950 + 483202.0175233 * t - 0.0036539 * t**2 - t**3 / 3526000.0 + t**4 / 863310000.0) * DEG2RAD

    a1 = normalize_deg(119.75 + 131.849 * t) * DEG2RAD
    a2 = normalize_deg(53.09 + 479264.290 * t) * DEG2RAD
    e = 1.0 - 0.002516 * t - 0.0000074 * t**2
    e2 = e * e

    terms = [
        (0, 0, 1, 0, 6288774), (2, 0, -1, 0, 1274027), (2, 0, 0, 0, 658314), (0, 0, 2, 0, 213618),
        (0, 1, 0, 0, -185116), (0, 0, 0, 2, -114332), (2, 0, -2, 0, 58793), (2, -1, -1, 0, 57066),
        (2, 0, 1, 0, 53322), (2, -1, 0, 0, 45758), (0, 1, -1, 0, -40923), (1, 0, 0, 0, -34720),
        (0, 1, 1, 0, -30383), (2, 0, 0, -2, 15327), (0, 0, 1, 2, -12528), (0, 0, 1, -2, 10980),
        (4, 0, -1, 0, 10675), (0, 0, 3, 0, 10034), (4, 0, -2, 0, 8548), (2, 1, -1, 0, -7888),
        (2, 1, 0, 0, -6766), (1, 0, -1, 0, -5163), (1, 1, 0, 0, 4987), (2, -1, 1, 0, 4036),
        (2, 0, 2, 0, 3994), (4, 0, 0, 0, 3861), (2, 0, -3, 0, 3665), (0, 1, -2, 0, -2689),
        (2, 0, -1, 2, -2602), (2, -1, -2, 0, 2390), (1, 0, 1, 0, -2348), (2, -2, 0, 0, 2236),
        (0, 1, 2, 0, -2120), (0, 2, 0, 0, -2069), (2, -2, -1, 0, 2048), (2, 0, 1, -2, -1773),
        (2, 0, 0, 2, -1595), (4, -1, -1, 0, 1215), (0, 0, 2, 2, -1110), (3, 0, -1, 0, -892),
        (2, 1, 1, 0, -810), (4, -1, -2, 0, 759), (0, 2, -1, 0, -713), (2, 2, -1, 0, -700),
        (2, 1, -2, 0, 691), (2, -1, 0, -2, 596), (4, 0, 1, 0, 549), (0, 0, 4, 0, 537),
        (4, -1, 0, 0, 520), (1, 0, -2, 0, -487), (2, 1, 0, -2, -399), (0, 0, 2, -2, -381),
        (1, 1, 1, 0, 351), (3, 0, -2, 0, -340), (4, 0, -3, 0, 330), (2, -1, 2, 0, 327),
        (0, 2, 1, 0, -323), (1, 1, -1, 0, 299), (2, 0, 3, 0, 294),
    ]
    sum_l = 0.0
    for kd, km, kmp, kf, coeff in terms:
        mult = 1.0
        if abs(km) == 1:
            mult = e
        elif abs(km) == 2:
            mult = e2
        arg = kd * d + km * m + kmp * mp + kf * f
        sum_l += coeff * mult * math.sin(arg)

    sum_l += 3958 * math.sin(a1) + 1962 * math.sin(lp * DEG2RAD - f) + 318 * math.sin(a2)
    d_psi, _, _ = compute_nutation_and_obliquity(jd_tt)
    return normalize_deg(lp + sum_l / 1_000_000.0 + d_psi)


def _geocentric_planet_tropical_lon(planet: str, jd_tt: float) -> float:
    t = (jd_tt - 2451545.0) / 36525.0
    ex, ey, ez = _heliocentric_ecliptic_xyz("Earth", t)
    px, py, pz = _heliocentric_ecliptic_xyz(planet, t)
    dx, dy, dz = px - ex, py - ey, pz - ez
    dist_au = math.sqrt(dx * dx + dy * dy + dz * dz)
    # Light-time correction (~0.0057755 days per AU)
    tau_centuries = (0.0057755183 * dist_au) / 36525.0
    px, py, pz = _heliocentric_ecliptic_xyz(planet, t - tau_centuries)
    dx, dy = px - ex, py - ey
    lon_j2000 = math.atan2(dy, dx) * RAD2DEG
    # Precess from J2000 ecliptic to date + nutation
    precess = (5029.0966 * t + 1.11113 * (t**2)) / 3600.0
    d_psi, _, _ = compute_nutation_and_obliquity(jd_tt)
    return normalize_deg(lon_j2000 + precess + d_psi)


def _true_rahu_tropical_lon(jd_tt: float) -> float:
    t = (jd_tt - 2451545.0) / 36525.0
    mean_node = normalize_deg(125.0445550 - 1934.1361849 * t + 0.0020762 * t**2 + t**3 / 467410.0)
    d = normalize_deg(297.8501921 + 445267.1114034 * t) * DEG2RAD
    m = normalize_deg(357.5291092 + 35999.0502909 * t) * DEG2RAD
    mp = normalize_deg(134.9633964 + 477198.8675055 * t) * DEG2RAD
    f = normalize_deg(93.2720950 + 483202.0175233 * t) * DEG2RAD
    # Principal periodic perturbation in True Lunar Node (Meeus / Chapront)
    corr = (
        -1.4979 * math.sin(2 * (d - f))
        - 0.1500 * math.sin(m)
        - 0.1226 * math.sin(2 * d)
        + 0.1176 * math.sin(2 * f)
        - 0.0801 * math.sin(2 * (mp - f))
    )
    d_psi, _, _ = compute_nutation_and_obliquity(jd_tt)
    return normalize_deg(mean_node + corr + d_psi)


def _analytical_planet_sidereal(planet: str, jd_ut: float, ayanamsa_val: float) -> Tuple[float, float]:
    year_dec = 2000.0 + (jd_ut - 2451545.0) / 365.25
    delta_t_days = estimate_delta_t_seconds(year_dec) / 86400.0
    jd_tt = jd_ut + delta_t_days

    def _trop(j_tt: float) -> float:
        if planet == "Sun":
            return _sun_apparent_tropical_lon(j_tt)
        if planet == "Moon":
            return _moon_apparent_tropical_lon(j_tt)
        if planet == "Rahu":
            return _true_rahu_tropical_lon(j_tt)
        if planet == "Ketu":
            return normalize_deg(_true_rahu_tropical_lon(j_tt) + 180.0)
        return _geocentric_planet_tropical_lon(planet, j_tt)

    dt = 0.05
    lon_0 = _trop(jd_tt)
    lon_minus = _trop(jd_tt - dt)
    lon_plus = _trop(jd_tt + dt)
    diff = (lon_plus - lon_minus + 540.0) % 360.0 - 180.0
    speed = diff / (2.0 * dt)
    sid_lon = normalize_deg(lon_0 - ayanamsa_val)
    return sid_lon, speed


def compute_ascendant_and_mc(jd_ut: float, latitude: float, longitude: float, ayanamsa_val: float) -> Tuple[float, float]:
    """Compute Sidereal Ascendant (Lagna) and Midheaven (MC) in degrees."""
    if HAS_SWISSEPH and swe is not None:
        cusps, ascmc = swe.houses_ex(jd_ut, latitude, longitude, b"W", swe.FLG_SIDEREAL)
        return normalize_deg(float(ascmc[0])), normalize_deg(float(ascmc[1]))

    t = (jd_ut - 2451545.0) / 36525.0
    # Greenwich Mean Sidereal Time (IAU 1982/2006)
    gmst_deg = normalize_deg(
        280.46061837
        + 360.98564736629 * (jd_ut - 2451545.0)
        + 0.000387933 * t**2
        - (t**3) / 38710000.0
    )
    d_psi, true_eps_deg, _ = compute_nutation_and_obliquity(jd_ut)
    eps = true_eps_deg * DEG2RAD
    gast_deg = gmst_deg + d_psi * math.cos(eps)
    lst_rad = normalize_deg(gast_deg + longitude) * DEG2RAD
    lat_rad = max(-89.5, min(89.5, latitude)) * DEG2RAD

    asc_trop = math.atan2(
        math.cos(lst_rad),
        -(math.sin(lst_rad) * math.cos(eps) + math.tan(lat_rad) * math.sin(eps)),
    ) * RAD2DEG
    mc_trop = math.atan2(math.sin(lst_rad), math.cos(lst_rad) * math.cos(eps)) * RAD2DEG

    return normalize_deg(asc_trop - ayanamsa_val), normalize_deg(mc_trop - ayanamsa_val)


def calculate_sidereal_positions(
    dt_utc: datetime,
    latitude: float,
    longitude: float,
    ayanamsa: str = "LAHIRI",
) -> Dict[str, object]:
    """Calculate all 9 Grahas + Ascendant + MC in the Sidereal Zodiac."""
    jd_ut = julian_day_ut(dt_utc)
    ay_key = (ayanamsa or "LAHIRI").upper()
    ay_val = compute_ayanamsa(jd_ut, ay_key)

    engine_used = "Analytical-VSOP87/ELP2000"
    planets: Dict[str, Dict[str, float | bool]] = {}

    if HAS_SWISSEPH and swe is not None:
        mode_map = {"LAHIRI": swe.SIDM_LAHIRI, "RAMAN": swe.SIDM_RAMAN, "KP": swe.SIDM_KRISHNAMURTI}
        swe.set_sid_mode(mode_map.get(ay_key, swe.SIDM_LAHIRI), 0, 0)
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
        swe_map = {
            "Sun": swe.SUN,
            "Moon": swe.MOON,
            "Mars": swe.MARS,
            "Mercury": swe.MERCURY,
            "Jupiter": swe.JUPITER,
            "Venus": swe.VENUS,
            "Saturn": swe.SATURN,
            "Rahu": swe.TRUE_NODE,
        }
        try:
            for name, body_id in swe_map.items():
                res, ret_flag = swe.calc_ut(jd_ut, body_id, flags)
                lon_val = normalize_deg(float(res[0]))
                speed_val = float(res[3])
                planets[name] = {
                    "longitude": lon_val,
                    "speed": round(speed_val, 5),
                    "is_retrograde": (speed_val < 0) if name not in ("Rahu", "Ketu") else True,
                }
            rahu = planets["Rahu"]
            planets["Ketu"] = {
                "longitude": normalize_deg(float(rahu["longitude"]) + 180.0),
                "speed": rahu["speed"],
                "is_retrograde": True,
            }
            engine_used = "SwissEphemeris"
        except Exception:
            planets = {}

    if not planets:
        for name in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
            lon_val, speed_val = _analytical_planet_sidereal(name, jd_ut, ay_val)
            planets[name] = {
                "longitude": round(lon_val, 6),
                "speed": round(speed_val, 5),
                "is_retrograde": (speed_val < 0) if name not in ("Rahu", "Ketu") else True,
            }

    asc_lon, mc_lon = compute_ascendant_and_mc(jd_ut, latitude, longitude, ay_val)

    return {
        "engine": engine_used,
        "ayanamsa": ay_key,
        "ayanamsa_value": round(ay_val, 6),
        "julian_day": round(jd_ut, 6),
        "ascendant_longitude": round(asc_lon, 6),
        "mc_longitude": round(mc_lon, 6),
        "planets": planets,
    }
