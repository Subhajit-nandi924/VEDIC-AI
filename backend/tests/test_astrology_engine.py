"""Real Astronomical, Kundli, 7 Divisional Charts, Vimshottari Dasha, and PDF tests."""
from datetime import date, datetime, timezone

from app.astrology.dasha import calculate_vimshottari_dasha
from app.astrology.ephemeris import compute_ayanamsa, julian_day_ut
from app.astrology.kundli import generate_full_kundli
from app.astrology.yogas_doshas import analyze_yogas_and_doshas


def test_lahiri_ayanamsa_and_astronomical_accuracy():
    # At J2000.0 (2000-01-01 12:00 UTC), Lahiri Ayanamsa is ~23.857°
    jd = julian_day_ut(datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc))
    assert abs(jd - 2451545.0) < 1e-6
    ay = compute_ayanamsa(jd, "LAHIRI")
    assert 23.84 < ay < 23.88

    # Deterministic check on Kolkata 1995-05-15 08:30 IST
    k = generate_full_kundli("Test Native", date(1995, 5, 15), "08:30", 22.5726, 88.3639, "Asia/Kolkata")
    assert k["ayanamsa"] == "LAHIRI"
    assert k["sun_rashi"] == "Vrishabh"  # Sidereal Sun in May 15 is early Taurus
    assert k["moon_rashi"] == "Vrishchik"  # Full Moon in May 1995 is Scorpio
    assert k["ascendant"]["rashi"] == "Mithun"

    # All 7 charts present with 12 houses each
    for chart_key in ("D1", "D9", "D10", "D7", "D12", "Moon", "Bhava"):
        assert chart_key in k["charts"]
        assert len(k["charts"][chart_key]["houses"]) == 12

    # 9 Grahas calculated with Nakshatra & Aspects
    assert len(k["planets"]) == 9
    for p in k["planets"]:
        assert 1 <= p["house"] <= 12
        assert 1 <= p["nakshatra_pada"] <= 4
        assert len(p["aspects"]["houses"]) >= 1


def test_vimshottari_dasha_and_yogas():
    k = generate_full_kundli("Dasha Check", date(1995, 5, 15), "08:30", 22.5726, 88.3639, "Asia/Kolkata")
    dasha = calculate_vimshottari_dasha(
        k["moon_longitude"],
        datetime(1995, 5, 15, 3, 0, tzinfo=timezone.utc),
        reference_now=datetime(2026, 12, 31, 0, 0, tzinfo=timezone.utc),
    )
    assert dasha["current_mahadasha"]["planet"] in ("Saturn", "Mercury", "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter")
    assert len(dasha["mahadashas"]) == 10
    assert len(dasha["mahadashas"][0]["antardashas"]) >= 1
    assert "pratyantardashas" in dasha["mahadashas"][0]["antardashas"][0]

    yd = analyze_yogas_and_doshas(k)
    assert len(yd["yogas"]) >= 4
    assert len(yd["doshas"]) >= 3


def test_kundli_api_generate_save_pdf_and_delete(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Ananya Roy",
            "email": "ananya@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    gen = client.post(
        "/api/kundli/generate",
        headers=headers,
        json={
            "full_name": "Ananya Roy",
            "date_of_birth": "1996-08-15",
            "time_of_birth": "07:45",
            "birth_city": "Kolkata",
            "birth_state": "West Bengal",
            "birth_country": "India",
            "latitude": 22.5726,
            "longitude": 88.3639,
            "timezone": "Asia/Kolkata",
            "ayanamsa": "LAHIRI",
        },
    )
    assert gen.status_code == 201
    report = gen.json()
    kundli_id = report["id"]
    assert len(report["planets"]) == 9
    assert "D9" in report["charts"]

    # PDF export works and returns real PDF header
    pdf = client.get(f"/api/kundli/{kundli_id}/pdf", headers=headers)
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF")

    # Listing & deleting works
    my = client.get("/api/kundli/my", headers=headers)
    assert my.status_code == 200
    assert len(my.json()["kundlis"]) == 1

    del_res = client.delete(f"/api/kundli/{kundli_id}", headers=headers)
    assert del_res.status_code == 200
