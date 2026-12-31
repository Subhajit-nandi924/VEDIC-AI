"""Real Vedic Anka Jyotish, Chaldean, Pythagorean & Lo Shu Grid Numerology Engine."""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List

CHALDEAN_MAP = {
    **{c: 1 for c in "AIJQY"},
    **{c: 2 for c in "BKR"},
    **{c: 3 for c in "CGLS"},
    **{c: 4 for c in "DMT"},
    **{c: 5 for c in "EHNX"},
    **{c: 6 for c in "UVW"},
    **{c: 7 for c in "OZ"},
    **{c: 8 for c in "FP"},
}

PYTHAGOREAN_MAP = {chr(65 + i): (i % 9) + 1 for i in range(26)}

NUMBER_PROFILES: Dict[int, Dict[str, Any]] = {
    1: {"planet": "Sun (Surya)", "trait": "Leadership, originality, ambition, and independent drive.", "lucky_days": "Sunday, Monday", "lucky_colors": "Gold, Saffron, Warm Yellow", "caution": "Avoid stubbornness or ego clashes."},
    2: {"planet": "Moon (Chandra)", "trait": "Empathy, intuition, diplomacy, and artistic sensitivity.", "lucky_days": "Monday, Friday", "lucky_colors": "White, Cream, Silver", "caution": "Guard against overthinking and mood fluctuations."},
    3: {"planet": "Jupiter (Guru)", "trait": "Wisdom, creativity, communication, and optimistic expansion.", "lucky_days": "Thursday, Tuesday", "lucky_colors": "Yellow, Mustard, Violet", "caution": "Keep focus and avoid scattering energy across too many goals."},
    4: {"planet": "Rahu (Uranus)", "trait": "Discipline, unconventional thinking, systems, and perseverance.", "lucky_days": "Saturday, Sunday", "lucky_colors": "Electric Blue, Grey, Khaki", "caution": "Maintain patience and avoid abrupt decisions."},
    5: {"planet": "Mercury (Budha)", "trait": "Adaptability, intellect, commerce, travel, and communication.", "lucky_days": "Wednesday, Friday", "lucky_colors": "Emerald Green, Light Grey", "caution": "Avoid restlessness and stay consistent with commitments."},
    6: {"planet": "Venus (Shukra)", "trait": "Harmony, aesthetics, family care, relationships, and comfort.", "lucky_days": "Friday, Wednesday", "lucky_colors": "White, Pastel Pink, Sky Blue", "caution": "Balance generosity with personal boundaries."},
    7: {"planet": "Ketu (Neptune)", "trait": "Introspection, research, spirituality, and analytical depth.", "lucky_days": "Monday, Thursday", "lucky_colors": "Light Green, Cream, White", "caution": "Share feelings openly rather than withdrawing completely."},
    8: {"planet": "Saturn (Shani)", "trait": "Endurance, karma, justice, organizational strength, and long-term success.", "lucky_days": "Saturday, Friday", "lucky_colors": "Dark Blue, Charcoal, Indigo", "caution": "Stay patient with gradual progress and prioritize work-life balance."},
    9: {"planet": "Mars (Mangal)", "trait": "Courage, humanitarianism, energy, and decisive action.", "lucky_days": "Tuesday, Thursday", "lucky_colors": "Coral Red, Crimson, Saffron", "caution": "Channel intensity constructively and avoid impulsiveness."},
}


def _reduce_digit(n: int) -> int:
    while n > 9:
        n = sum(int(d) for d in str(n))
    return max(1, n)


def calculate_numerology(full_name: str, dob: date, target_year: int | None = None) -> Dict[str, Any]:
    yr = target_year or date.today().year
    mulank = _reduce_digit(dob.day)
    bhagyank = _reduce_digit(sum(int(c) for c in dob.strftime("%Y%m%d")))

    letters = [c for c in full_name.upper() if "A" <= c <= "Z"]
    chaldean_raw = sum(CHALDEAN_MAP.get(c, 0) for c in letters)
    pythagorean_raw = sum(PYTHAGOREAN_MAP.get(c, 0) for c in letters)
    chaldean_num = _reduce_digit(chaldean_raw) if chaldean_raw else mulank
    pythagorean_num = _reduce_digit(pythagorean_raw) if pythagorean_raw else mulank

    personal_year = _reduce_digit(dob.day + dob.month + sum(int(c) for c in str(yr)))

    # Lo Shu Grid from DOB digits + Mulank + Bhagyank
    dob_digits = [int(c) for c in dob.strftime("%d%m%Y") if c != "0"]
    all_grid_digits = dob_digits + [mulank, bhagyank]
    counts: Dict[str, int] = {str(d): all_grid_digits.count(d) for d in range(1, 10)}

    # Standard Lo Shu layout rows: [4,9,2], [3,5,7], [8,1,6]
    grid_rows = [
        [{"num": 4, "count": counts["4"]}, {"num": 9, "count": counts["9"]}, {"num": 2, "count": counts["2"]}],
        [{"num": 3, "count": counts["3"]}, {"num": 5, "count": counts["5"]}, {"num": 7, "count": counts["7"]}],
        [{"num": 8, "count": counts["8"]}, {"num": 1, "count": counts["1"]}, {"num": 6, "count": counts["6"]}],
    ]
    missing = [int(k) for k, v in counts.items() if v == 0]
    planes = {
        "Mental Plane (4-9-2)": all(counts[str(n)] > 0 for n in (4, 9, 2)),
        "Emotional Plane (3-5-7)": all(counts[str(n)] > 0 for n in (3, 5, 7)),
        "Practical Plane (8-1-6)": all(counts[str(n)] > 0 for n in (8, 1, 6)),
        "Will Power Plane (9-5-1)": all(counts[str(n)] > 0 for n in (9, 5, 1)),
    }

    m_prof = NUMBER_PROFILES[mulank]
    b_prof = NUMBER_PROFILES[bhagyank]
    py_prof = NUMBER_PROFILES[personal_year]

    return {
        "full_name": full_name,
        "date_of_birth": dob.isoformat(),
        "mulank": mulank,
        "bhagyank": bhagyank,
        "name_number_chaldean": chaldean_num,
        "name_number_chaldean_compound": chaldean_raw,
        "name_number_pythagorean": pythagorean_num,
        "personal_year": personal_year,
        "target_year": yr,
        "loshu_grid": {
            "rows": grid_rows,
            "counts": counts,
            "missing_numbers": missing,
            "active_planes": [name for name, active in planes.items() if active],
        },
        "interpretations": {
            "mulank": {"number": mulank, **m_prof},
            "bhagyank": {"number": bhagyank, **b_prof},
            "personal_year_theme": {
                "year": yr,
                "number": personal_year,
                "planet": py_prof["planet"],
                "guidance": f"Personal Year {personal_year} ({py_prof['planet']}) emphasizes {py_prof['trait']}",
            },
            "name_harmony": (
                f"Chaldean Name Number {chaldean_num} ({NUMBER_PROFILES[chaldean_num]['planet']}) works alongside your "
                f"Mulank {mulank} ({m_prof['planet']}) and Bhagyank {bhagyank} ({b_prof['planet']})."
            ),
        },
        "disclaimer": "Numerology is a traditional symbolic system for self-reflection and does not guarantee future events.",
    }
