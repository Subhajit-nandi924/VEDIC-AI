"""Accurate Vimshottari Dasha Calculator (Mahadasha, Antardasha, Pratyantardasha)."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List

from app.astrology.kundli import get_nakshatra_info

# Vimshottari order & years (total = 120 years)
VIMSHOTTARI_ORDER = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17),
]
DASHA_YEARS = dict(VIMSHOTTARI_ORDER)
SIDEREAL_YEAR_DAYS = 365.2425


def _add_years_days(dt: datetime, years: float) -> datetime:
    return dt + timedelta(days=years * SIDEREAL_YEAR_DAYS)


def _build_pratyantardashas(
    maha_lord: str,
    antar_lord: str,
    antar_start: datetime,
    antar_years: float,
    now_dt: datetime,
) -> List[Dict[str, Any]]:
    start_idx = next(i for i, (p, _) in enumerate(VIMSHOTTARI_ORDER) if p == antar_lord)
    pratyantars = []
    cursor = antar_start
    for offset in range(9):
        p_lord, p_yrs = VIMSHOTTARI_ORDER[(start_idx + offset) % 9]
        dur_years = antar_years * (p_yrs / 120.0)
        end_dt = _add_years_days(cursor, dur_years)
        is_current = cursor <= now_dt < end_dt
        pratyantars.append({
            "mahadasha": maha_lord,
            "antardasha": antar_lord,
            "planet": p_lord,
            "start_date": cursor.date().isoformat(),
            "end_date": end_dt.date().isoformat(),
            "duration_days": round(dur_years * SIDEREAL_YEAR_DAYS, 1),
            "is_current": is_current,
            "status": "current" if is_current else ("past" if end_dt <= now_dt else "upcoming"),
        })
        cursor = end_dt
    return pratyantars


def _build_antardashas(
    maha_lord: str,
    maha_years: float,
    maha_start_theoretical: datetime,
    birth_dt: datetime,
    now_dt: datetime,
    include_pratyantar: bool = True,
) -> List[Dict[str, Any]]:
    start_idx = next(i for i, (p, _) in enumerate(VIMSHOTTARI_ORDER) if p == maha_lord)
    antars = []
    cursor = maha_start_theoretical
    for offset in range(9):
        a_lord, a_yrs = VIMSHOTTARI_ORDER[(start_idx + offset) % 9]
        dur_years = maha_years * (a_yrs / 120.0)
        end_dt = _add_years_days(cursor, dur_years)
        if end_dt <= birth_dt:
            cursor = end_dt
            continue
        effective_start = max(cursor, birth_dt)
        is_current = effective_start <= now_dt < end_dt
        entry: Dict[str, Any] = {
            "mahadasha": maha_lord,
            "planet": a_lord,
            "start_date": effective_start.date().isoformat(),
            "end_date": end_dt.date().isoformat(),
            "duration_years": round(dur_years, 2),
            "is_current": is_current,
            "status": "current" if is_current else ("past" if end_dt <= now_dt else "upcoming"),
        }
        if include_pratyantar:
            entry["pratyantardashas"] = _build_pratyantardashas(maha_lord, a_lord, cursor, dur_years, now_dt)
        antars.append(entry)
        cursor = end_dt
    return antars


def calculate_vimshottari_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    reference_now: datetime | None = None,
) -> Dict[str, Any]:
    """Compute exact Vimshottari Mahadasha, Antardasha, and Pratyantardasha timeline."""
    if birth_utc.tzinfo is None:
        birth_utc = birth_utc.replace(tzinfo=timezone.utc)
    now_dt = reference_now or datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)

    nak_info = get_nakshatra_info(moon_longitude)
    start_lord = nak_info["lord"]
    fraction_elapsed = nak_info["fraction_elapsed"]
    fraction_remaining = max(0.0, 1.0 - fraction_elapsed)

    start_idx = next(i for i, (p, _) in enumerate(VIMSHOTTARI_ORDER) if p == start_lord)
    first_total_years = DASHA_YEARS[start_lord]
    elapsed_years = first_total_years * fraction_elapsed
    balance_years = first_total_years * fraction_remaining

    # Theoretical start of the birth Mahadasha (before birth)
    theoretical_first_start = _add_years_days(birth_utc, -elapsed_years)

    mahadashas: List[Dict[str, Any]] = []
    cursor_theoretical = theoretical_first_start
    # Generate full 120-year cycle (10 periods to cover balance + full cycle if longevity > 100)
    for step in range(10):
        lord, total_yrs = VIMSHOTTARI_ORDER[(start_idx + step) % 9]
        end_dt = _add_years_days(cursor_theoretical, total_yrs)
        effective_start = birth_utc if step == 0 else cursor_theoretical
        is_current = effective_start <= now_dt < end_dt

        antars = _build_antardashas(
            maha_lord=lord,
            maha_years=total_yrs,
            maha_start_theoretical=cursor_theoretical,
            birth_dt=birth_utc,
            now_dt=now_dt,
            include_pratyantar=True,
        )

        mahadashas.append({
            "planet": lord,
            "total_years": total_yrs,
            "effective_years": round(balance_years if step == 0 else total_yrs, 2),
            "start_date": effective_start.date().isoformat(),
            "end_date": end_dt.date().isoformat(),
            "is_current": is_current,
            "status": "current" if is_current else ("past" if end_dt <= now_dt else "upcoming"),
            "antardashas": antars,
        })
        cursor_theoretical = end_dt

    current_maha = next((m for m in mahadashas if m["is_current"]), mahadashas[0])
    current_antar = next((a for a in current_maha["antardashas"] if a["is_current"]), current_maha["antardashas"][0])
    current_pratyantar = next(
        (p for p in current_antar.get("pratyantardashas", []) if p["is_current"]),
        current_antar.get("pratyantardashas", [{}])[0] if current_antar.get("pratyantardashas") else None,
    )

    upcoming_mahas = [
        {"planet": m["planet"], "start_date": m["start_date"], "end_date": m["end_date"], "years": m["effective_years"]}
        for m in mahadashas if m["status"] == "upcoming"
    ]
    past_mahas = [
        {"planet": m["planet"], "start_date": m["start_date"], "end_date": m["end_date"], "years": m["effective_years"]}
        for m in mahadashas if m["status"] == "past"
    ]

    return {
        "birth_nakshatra": nak_info["nakshatra"],
        "birth_nakshatra_pada": nak_info["pada"],
        "birth_nakshatra_lord": start_lord,
        "balance_at_birth_years": round(balance_years, 3),
        "current_mahadasha": {
            "planet": current_maha["planet"],
            "start_date": current_maha["start_date"],
            "end_date": current_maha["end_date"],
        },
        "current_antardasha": {
            "planet": current_antar["planet"],
            "start_date": current_antar["start_date"],
            "end_date": current_antar["end_date"],
        },
        "current_pratyantardasha": current_pratyantar,
        "upcoming_mahadashas": upcoming_mahas,
        "past_mahadashas": past_mahas,
        "mahadashas": mahadashas,
    }
