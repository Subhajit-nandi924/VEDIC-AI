"""Tests for upgraded AstroTalk-style modules: Muhurat, Numerology, Palmistry, Learning, Calendar, Reports, Love AI, System Monitoring."""
import io
from PIL import Image
from tests.conftest import create_seeded_account


def test_shubh_muhurat_learning_and_calendar(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Poulomi Sen",
            "email": "poulomi@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Generate Kundli first so Personal Calendar personalizes against Natal Moon
    k = client.post(
        "/api/kundli/generate",
        headers=headers,
        json={
            "full_name": "Poulomi Sen",
            "date_of_birth": "1996-03-21",
            "time_of_birth": "06:40",
            "birth_city": "Kolkata",
            "birth_country": "India",
            "latitude": 22.5726,
            "longitude": 88.3639,
            "timezone": "Asia/Kolkata",
        },
    )
    assert k.status_code == 201

    muh = client.get("/api/muhurat?date=2026-12-31&lat=22.5726&lon=88.3639&tz=Asia/Kolkata", headers=headers)
    assert muh.status_code == 200
    mdata = muh.json()
    assert len(mdata["day_choghadiya"]) == 8
    assert len(mdata["night_choghadiya"]) == 8
    assert len(mdata["planetary_horas"]) == 12
    assert mdata["key_muhurats"]["brahma_muhurat"] != "N/A"

    learn = client.get("/api/learning-centre")
    assert learn.status_code == 200
    assert len(learn.json()["modules"]) >= 5

    cal = client.get("/api/calendar?year=2026&month=12", headers=headers)
    assert cal.status_code == 200
    cdata = cal.json()
    assert cdata["personalized"] is True
    assert len(cdata["days"]) == 31

    note = client.post(
        "/api/calendar/notes",
        headers=headers,
        json={"event_date": "2026-12-31", "title": "Ekadashi Sankalpa", "category": "fasting"},
    )
    assert note.status_code == 201

    cal_pdf = client.get("/api/calendar/pdf?year=2026&month=12", headers=headers)
    assert cal_pdf.status_code == 200
    assert cal_pdf.content.startswith(b"%PDF")


def test_numerology_palmistry_reports_and_love_ai(client, db_session):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sourav Bose",
            "email": "sourav@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Kundli + Love AI Banglish query with follow-up prompt
    client.post(
        "/api/kundli/generate",
        headers=headers,
        json={
            "full_name": "Sourav Bose",
            "date_of_birth": "1995-05-15",
            "time_of_birth": "08:30",
            "birth_city": "Kolkata",
            "birth_country": "India",
            "latitude": 22.5726,
            "longitude": 88.3639,
            "timezone": "Asia/Kolkata",
        },
    )
    chat = client.post("/api/ai/chat", headers=headers, json={"message": "Amar love life kemon jabe?"})
    assert chat.status_code == 200
    reply = chat.json()["assistant_message"]["content"]
    assert "5th House" in reply
    assert "?" in reply  # AI asks relevant follow-up question

    # Numerology + PDF
    num = client.post(
        "/api/numerology/calculate",
        headers=headers,
        json={"full_name": "Sourav Bose", "date_of_birth": "1995-05-15", "target_year": 2026},
    )
    assert num.status_code == 200
    ndata = num.json()
    assert ndata["mulank"] == 6
    assert ndata["bhagyank"] == 8
    assert ndata["id"]

    num_pdf = client.get(f"/api/numerology/{ndata['id']}/pdf", headers=headers)
    assert num_pdf.status_code == 200
    assert num_pdf.content.startswith(b"%PDF")

    # Palmistry with real uploaded PNG image bytes
    img = Image.new("RGB", (120, 140), color=(210, 180, 160))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    palm = client.post(
        "/api/palmistry/analyze",
        headers=headers,
        data={"hand_side": "right", "hand_shape": "Earth", "dominant_mount": "Jupiter"},
        files={"palm_image": ("palm.png", buf, "image/png")},
    )
    assert palm.status_code == 200
    pdata = palm.json()
    assert pdata["image_metrics"]["width"] == 120
    assert "Hastarekha Shastra" in pdata["interpretation"]

    # Reports Hub summary
    rep = client.get("/api/reports/summary", headers=headers)
    assert rep.status_code == 200
    assert len(rep.json()["kundlis"]) >= 1
    assert len(rep.json()["numerology"]) >= 1

    # Horoscope view tracking + Admin system monitoring
    client.get("/api/horoscope?rashi=Mesh&period=daily", headers=headers)
    create_seeded_account(db_session, "sysadmin@example.com", "ADMIN", "AdminPass123!")
    a_tok = client.post("/api/auth/login", json={"email": "sysadmin@example.com", "password": "AdminPass123!"}).json()["access_token"]
    a_hdr = {"Authorization": f"Bearer {a_tok}"}

    dash = client.get("/api/admin/dashboard", headers=a_hdr)
    assert dash.status_code == 200
    assert dash.json()["stats"]["total_horoscope_views"] >= 1
    assert dash.json()["stats"]["total_numerology_reports"] >= 1
    assert dash.json()["stats"]["total_palmistry_readings"] >= 1

    sys_mon = client.get("/api/admin/system", headers=a_hdr)
    assert sys_mon.status_code == 200
    assert sys_mon.json()["system"]["status"] == "healthy"
