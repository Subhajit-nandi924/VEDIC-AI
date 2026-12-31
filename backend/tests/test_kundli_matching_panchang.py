"""Panchang, Horoscope, Ashtakoota Kundli Matching, and Location Search tests."""


def test_panchang_horoscope_and_locations(client):
    loc = client.get("/api/locations/search?q=Dhaka")
    assert loc.status_code == 200
    assert any(c["city"] == "Dhaka" for c in loc.json()["results"])

    panchang = client.get("/api/panchang?date=2026-12-31&lat=22.5726&lon=88.3639&tz=Asia/Kolkata&city=Kolkata")
    assert panchang.status_code == 200
    pdata = panchang.json()
    assert pdata["tithi"]["name"]
    assert pdata["nakshatra"]["name"]
    assert pdata["sunrise"] != "N/A"
    assert pdata["sunset"] != "N/A"
    assert pdata["rahu_kaal"] != "N/A"
    assert pdata["abhijit_muhurat"] != "N/A"

    for period in ("daily", "tomorrow", "weekly", "monthly", "yearly"):
        h = client.get(f"/api/horoscope?period={period}")
        assert h.status_code == 200
        assert len(h.json()["horoscopes"]) == 12


def test_ashtakoota_kundli_matching(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Match Tester",
            "email": "matcher@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    res = client.post(
        "/api/kundli/matching",
        headers=headers,
        json={
            "person1": {
                "full_name": "Person A",
                "date_of_birth": "1995-05-15",
                "time_of_birth": "08:30",
                "birth_city": "Kolkata",
                "birth_country": "India",
                "latitude": 22.5726,
                "longitude": 88.3639,
                "timezone": "Asia/Kolkata",
            },
            "person2": {
                "full_name": "Person B",
                "date_of_birth": "1997-11-22",
                "time_of_birth": "14:20",
                "birth_city": "Dhaka",
                "birth_country": "Bangladesh",
                "latitude": 23.8103,
                "longitude": 90.4125,
                "timezone": "Asia/Dhaka",
            },
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert 0.0 <= data["total_guna_score"] <= 36.0
    assert len(data["ashtakoota"]["kootas"]) == 8
    assert "person1_d1" in data["charts"]
    assert "person2_d1" in data["charts"]

    hist = client.get("/api/kundli/matching/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()["history"]) >= 1
