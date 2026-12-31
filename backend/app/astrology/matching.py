"""Traditional Vedic Ashtakoota Kundli Matching (36 Guna Milan) & Mangal Dosha Comparison."""
from __future__ import annotations

from datetime import date
from typing import Any, Dict

from app.astrology.kundli import RASHIS, generate_full_kundli
from app.astrology.yogas_doshas import analyze_yogas_and_doshas

# Nakshatra attributes by index (0..26)
# Varna: Brahmin(3), Kshatriya(2), Vaishya(1), Shudra(0) by Rashi element:
# Water(3,7,11)=Brahmin(3), Fire(0,4,8)=Kshatriya(2), Earth(1,5,9)=Vaishya(1), Air(2,6,10)=Shudra(0)
RASHI_VARNA = {3: 3, 7: 3, 11: 3, 0: 2, 4: 2, 8: 2, 1: 1, 5: 1, 9: 1, 2: 0, 6: 0, 10: 0}
VARNA_LABELS = {3: "Brahmin", 2: "Kshatriya", 1: "Vaishya", 0: "Shudra"}

# Vashya groups by Rashi index
# Quadruped: Aries(0), Taurus(1), 2nd half Sag(8), 1st half Cap(9)
# Human: Gemini(2), Virgo(5), Libra(6), 1st half Sag(8), Aquarius(10)
# Jalachara (Water): Cancer(3), 2nd half Cap(9), Pisces(11)
# Vanachara (Wild): Leo(4)
# Keeta (Insect): Scorpio(7)
def _vashya_group(rashi_idx: int, deg_in_sign: float) -> str:
    if rashi_idx in (0, 1):
        return "Chatushpada"
    if rashi_idx in (2, 5, 6, 10):
        return "Dwipada"
    if rashi_idx in (3, 11):
        return "Jalachara"
    if rashi_idx == 4:
        return "Vanachara"
    if rashi_idx == 7:
        return "Keeta"
    if rashi_idx == 8:
        return "Dwipada" if deg_in_sign < 15.0 else "Chatushpada"
    return "Chatushpada" if deg_in_sign < 15.0 else "Jalachara"


# Yoni (0..13) for 27 Nakshatras
NAK_YONI = [
    "Horse", "Elephant", "Sheep", "Serpent", "Dog", "Cat", "Rat", "Sheep", "Cat",
    "Rat", "Cow", "Buffalo", "Tiger", "Buffalo", "Tiger", "Deer", "Deer", "Dog",
    "Dog", "Monkey", "Mongoose", "Monkey", "Lion", "Horse", "Lion", "Cow", "Elephant",
]
YONI_ENEMIES = {
    ("Cow", "Tiger"), ("Tiger", "Cow"),
    ("Horse", "Buffalo"), ("Buffalo", "Horse"),
    ("Dog", "Deer"), ("Deer", "Dog"),
    ("Cat", "Rat"), ("Rat", "Cat"),
    ("Elephant", "Lion"), ("Lion", "Elephant"),
    ("Monkey", "Sheep"), ("Sheep", "Monkey"),
    ("Serpent", "Mongoose"), ("Mongoose", "Serpent"),
}
YONI_FRIENDLY = {
    ("Horse", "Deer"), ("Cow", "Buffalo"), ("Dog", "Monkey"), ("Elephant", "Sheep"),
}

# Gana for 27 Nakshatras: Deva, Manushya, Rakshasa
NAK_GANA = [
    "Deva", "Manushya", "Rakshasa", "Manushya", "Deva", "Manushya", "Deva", "Deva", "Rakshasa",
    "Rakshasa", "Manushya", "Manushya", "Deva", "Rakshasa", "Deva", "Rakshasa", "Deva", "Rakshasa",
    "Rakshasa", "Manushya", "Manushya", "Deva", "Rakshasa", "Rakshasa", "Manushya", "Manushya", "Deva",
]

# Nadi for 27 Nakshatras: Adi(0), Madhya(1), Antya(2)
NAK_NADI = [
    "Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi", "Adi", "Madhya", "Antya",
    "Antya", "Madhya", "Adi", "Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi",
    "Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi", "Adi", "Madhya", "Antya",
]

PLANET_FRIENDSHIP = {
    "Sun": {"friends": {"Moon", "Mars", "Jupiter"}, "neutral": {"Mercury"}, "enemies": {"Venus", "Saturn"}},
    "Moon": {"friends": {"Sun", "Mercury"}, "neutral": {"Mars", "Jupiter", "Venus", "Saturn"}, "enemies": set()},
    "Mars": {"friends": {"Sun", "Moon", "Jupiter"}, "neutral": {"Venus", "Saturn"}, "enemies": {"Mercury"}},
    "Mercury": {"friends": {"Sun", "Venus"}, "neutral": {"Mars", "Jupiter", "Saturn"}, "enemies": {"Moon"}},
    "Jupiter": {"friends": {"Sun", "Moon", "Mars"}, "neutral": {"Saturn"}, "enemies": {"Mercury", "Venus"}},
    "Venus": {"friends": {"Mercury", "Saturn"}, "neutral": {"Mars", "Jupiter"}, "enemies": {"Sun", "Moon"}},
    "Saturn": {"friends": {"Mercury", "Venus"}, "neutral": {"Jupiter"}, "enemies": {"Sun", "Moon", "Mars"}},
}


def _relation(p1: str, p2: str) -> str:
    if p1 == p2:
        return "friend"
    if p2 in PLANET_FRIENDSHIP[p1]["friends"]:
        return "friend"
    if p2 in PLANET_FRIENDSHIP[p1]["enemies"]:
        return "enemy"
    return "neutral"


def _compute_ashtakoota(k1: Dict[str, Any], k2: Dict[str, Any]) -> Dict[str, Any]:
    m1 = next(p for p in k1["planets"] if p["planet_name"] == "Moon")
    m2 = next(p for p in k2["planets"] if p["planet_name"] == "Moon")

    r1_idx, r2_idx = m1["sign_index"], m2["sign_index"]
    n1_idx = int(m1["longitude"] // (360.0 / 27.0)) % 27
    n2_idx = int(m2["longitude"] // (360.0 / 27.0)) % 27

    # 1. Varna (max 1) — Person 1 (bride/groom traditional order: groom >= bride, symmetric neutral support)
    v1, v2 = RASHI_VARNA[r1_idx], RASHI_VARNA[r2_idx]
    varna_score = 1.0 if v1 >= v2 else 0.0

    # 2. Vashya (max 2)
    vg1 = _vashya_group(r1_idx, m1["degree_in_sign"])
    vg2 = _vashya_group(r2_idx, m2["degree_in_sign"])
    if vg1 == vg2:
        vashya_score = 2.0
    elif {vg1, vg2} in ({"Dwipada", "Chatushpada"}, {"Dwipada", "Jalachara"}):
        vashya_score = 1.0
    elif "Vanachara" in {vg1, vg2} and "Keeta" not in {vg1, vg2}:
        vashya_score = 0.5
    else:
        vashya_score = 0.0

    # 3. Tara (max 3)
    t1 = ((n2_idx - n1_idx) % 27) % 9 + 1
    t2 = ((n1_idx - n2_idx) % 27) % 9 + 1
    inauspicious_tara = {3, 5, 7}
    ok1 = t1 not in inauspicious_tara
    ok2 = t2 not in inauspicious_tara
    tara_score = 3.0 if (ok1 and ok2) else (1.5 if (ok1 or ok2) else 0.0)

    # 4. Yoni (max 4)
    y1, y2 = NAK_YONI[n1_idx], NAK_YONI[n2_idx]
    if y1 == y2:
        yoni_score = 4.0
    elif (y1, y2) in YONI_ENEMIES:
        yoni_score = 0.0
    elif (y1, y2) in YONI_FRIENDLY or (y2, y1) in YONI_FRIENDLY:
        yoni_score = 3.0
    else:
        yoni_score = 2.0

    # 5. Graha Maitri (max 5)
    lord1, lord2 = RASHIS[r1_idx]["lord"], RASHIS[r2_idx]["lord"]
    rel12, rel21 = _relation(lord1, lord2), _relation(lord2, lord1)
    if lord1 == lord2 or (rel12 == "friend" and rel21 == "friend"):
        maitri_score = 5.0
    elif {rel12, rel21} == {"friend", "neutral"}:
        maitri_score = 4.0
    elif rel12 == "neutral" and rel21 == "neutral":
        maitri_score = 3.0
    elif {rel12, rel21} == {"friend", "enemy"}:
        maitri_score = 1.0
    elif {rel12, rel21} == {"neutral", "enemy"}:
        maitri_score = 0.5
    else:
        maitri_score = 0.0

    # 6. Gana (max 6)
    g1, g2 = NAK_GANA[n1_idx], NAK_GANA[n2_idx]
    if g1 == g2:
        gana_score = 6.0
    elif {g1, g2} == {"Deva", "Manushya"}:
        gana_score = 5.5
    elif (g1 == "Rakshasa" and g2 == "Deva") or (g1 == "Deva" and g2 == "Rakshasa"):
        gana_score = 1.0
    else:
        gana_score = 0.0

    # 7. Bhakoot (max 7)
    diff_rashi = ((r2_idx - r1_idx) % 12) + 1
    if diff_rashi in (1, 3, 4, 7, 10, 11):
        bhakoot_score = 7.0
        bhakoot_note = f"Favorable {diff_rashi}/{14 - diff_rashi if diff_rashi != 1 else 1} Moon sign relationship."
    else:
        # Traditional mitigation if Rashi lords are mutual friends or identical
        if lord1 == lord2 or (rel12 == "friend" and rel21 == "friend"):
            bhakoot_score = 7.0
            bhakoot_note = f"{diff_rashi}-house Moon separation mitigated by friendly Rashi lords ({lord1} & {lord2})."
        else:
            bhakoot_score = 0.0
            bhakoot_note = f"Challenging Bhakoot ({diff_rashi}-house separation between {RASHIS[r1_idx]['rashi']} and {RASHIS[r2_idx]['rashi']})."

    # 8. Nadi (max 8)
    nd1, nd2 = NAK_NADI[n1_idx], NAK_NADI[n2_idx]
    nadi_score = 8.0 if nd1 != nd2 else 0.0
    nadi_note = "Different Nadis (harmonious physiological & energetic alignment)." if nd1 != nd2 else f"Same Nadi ({nd1}) – traditional Nadi Dosha check applies."

    kootas = [
        {"name": "Varna", "score": varna_score, "max": 1, "person1": VARNA_LABELS[v1], "person2": VARNA_LABELS[v2], "description": "Spiritual temperament & work ethos alignment."},
        {"name": "Vashya", "score": vashya_score, "max": 2, "person1": vg1, "person2": vg2, "description": "Mutual attraction and harmony of temperament."},
        {"name": "Tara", "score": tara_score, "max": 3, "person1": m1["nakshatra"], "person2": m2["nakshatra"], "description": "Nakshatra luck & life rhythm compatibility."},
        {"name": "Yoni", "score": yoni_score, "max": 4, "person1": y1, "person2": y2, "description": "Instinctual compatibility & intimacy."},
        {"name": "Graha Maitri", "score": maitri_score, "max": 5, "person1": lord1, "person2": lord2, "description": "Mental & intellectual friendship between Rashi lords."},
        {"name": "Gana", "score": gana_score, "max": 6, "person1": g1, "person2": g2, "description": "Temperament match (Deva, Manushya, Rakshasa)."},
        {"name": "Bhakoot", "score": bhakoot_score, "max": 7, "person1": RASHIS[r1_idx]["rashi"], "person2": RASHIS[r2_idx]["rashi"], "description": bhakoot_note},
        {"name": "Nadi", "score": nadi_score, "max": 8, "person1": nd1, "person2": nd2, "description": nadi_note},
    ]
    total = round(sum(k["score"] for k in kootas), 1)
    return {"total_score": total, "max_score": 36.0, "kootas": kootas}


def match_kundlis(person1: Dict[str, Any], person2: Dict[str, Any]) -> Dict[str, Any]:
    """Compute real charts, Ashtakoota Guna Milan, and Mangal Dosha matching for two individuals."""
    k1 = generate_full_kundli(
        full_name=person1["full_name"],
        dob=date.fromisoformat(str(person1["date_of_birth"])),
        time_of_birth=person1["time_of_birth"],
        latitude=float(person1["latitude"]),
        longitude=float(person1["longitude"]),
        timezone_name=person1["timezone"],
    )
    k2 = generate_full_kundli(
        full_name=person2["full_name"],
        dob=date.fromisoformat(str(person2["date_of_birth"])),
        time_of_birth=person2["time_of_birth"],
        latitude=float(person2["latitude"]),
        longitude=float(person2["longitude"]),
        timezone_name=person2["timezone"],
    )

    yd1 = analyze_yogas_and_doshas(k1)
    yd2 = analyze_yogas_and_doshas(k2)
    m1_dosha = next(d for d in yd1["doshas"] if d["name"] == "Mangal Dosha")
    m2_dosha = next(d for d in yd2["doshas"] if d["name"] == "Mangal Dosha")

    ashtakoota = _compute_ashtakoota(k1, k2)
    total = ashtakoota["total_score"]

    if total >= 28:
        verdict = "Excellent Traditional Compatibility (Uttama)"
    elif total >= 21:
        verdict = "Good Compatibility (Madhyama – Favorable)"
    elif total >= 18:
        verdict = "Acceptable / Average Compatibility (Minimum Traditional Threshold)"
    else:
        verdict = "Low Ashtakoota Score (Requires Deeper Chart & D9 Review)"

    both_manglik = m1_dosha["present"] and m2_dosha["present"]
    neither_manglik = (not m1_dosha["present"]) and (not m2_dosha["present"])
    if neither_manglik:
        mangal_status = "No Mangal Dosha in either chart."
    elif both_manglik:
        mangal_status = "Both charts have Mangal Dosha indications, which traditionally neutralize one another."
    else:
        mangal_status = "One chart shows Mangal Dosha indicators while the other does not; check cancellations and Navamsa strength."

    interpretation = (
        f"Ashtakoota Guna Milan between {person1['full_name']} ({k1['moon_sign']}, {k1['moon_nakshatra']}) and "
        f"{person2['full_name']} ({k2['moon_sign']}, {k2['moon_nakshatra']}) yields {total} out of 36 Gunas — {verdict}. "
        f"Mangal Dosha check: {mangal_status} "
        f"Note: Traditional Vedic matching considers Guna Milan alongside D1, Navamsa (D9), and Dasha alignment, and is a cultural compatibility framework rather than deterministic certainty."
    )

    return {
        "person1_name": person1["full_name"],
        "person2_name": person2["full_name"],
        "total_guna_score": total,
        "max_guna_score": 36.0,
        "verdict": verdict,
        "ashtakoota": ashtakoota,
        "mangal_dosha": {
            "person1": m1_dosha,
            "person2": m2_dosha,
            "comparison_note": mangal_status,
        },
        "charts": {
            "person1_d1": k1["charts"]["D1"],
            "person2_d1": k2["charts"]["D1"],
            "person1_summary": {
                "ascendant": k1["ascendant"]["sign"],
                "moon_sign": k1["moon_sign"],
                "moon_nakshatra": k1["moon_nakshatra"],
                "sun_sign": k1["sun_sign"],
            },
            "person2_summary": {
                "ascendant": k2["ascendant"]["sign"],
                "moon_sign": k2["moon_sign"],
                "moon_nakshatra": k2["moon_nakshatra"],
                "sun_sign": k2["sun_sign"],
            },
        },
        "interpretation": interpretation,
    }
