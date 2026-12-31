"""Multilingual Banglish, Bengali, Hindi, Hinglish, English, Context & Privacy tests."""
from app.ai.language import detect_language, detect_topic, normalize_banglish_text


def test_banglish_spelling_normalization_and_language_detection():
    assert detect_language("Amar biye kobe hobe?") == "banglish"
    assert detect_language("Amr chakri kmn hbe? a6e vlo biya krbo") == "banglish"
    assert detect_language("Amar future and career kemon hobe please tell me") == "mixed_bengali_english"
    assert detect_language("আমার বিয়ে কবে হবে?") == "bengali"
    assert detect_language("मेरी शादी कब होगी?") == "hindi"
    assert detect_language("Meri shaadi kab hogi?") == "hinglish"
    assert detect_language("When will I get married?") == "english"

    norm = normalize_banglish_text("Amr biya kmn hbe? a6e vlo vobisshot?")
    assert "amar" in norm and "biye" in norm and "kemon" in norm and "hobe" in norm and "ache" in norm and "bhalo" in norm

    topic, sub = detect_topic("Love marriage hobe naki arranged?", previous_topic="marriage")
    assert topic == "marriage"
    assert sub["love_vs_arranged"] is True


def test_chart_grounded_banglish_conversation_and_isolation(client):
    # User A registers and generates Kundli
    u1 = client.post(
        "/api/auth/register",
        json={
            "full_name": "Subhojit Mondal",
            "email": "subhojit@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    ).json()
    h1 = {"Authorization": f"Bearer {u1['access_token']}"}

    client.post(
        "/api/kundli/generate",
        headers=h1,
        json={
            "full_name": "Subhojit Mondal",
            "date_of_birth": "1995-05-15",
            "time_of_birth": "08:30",
            "birth_city": "Kolkata",
            "birth_country": "India",
            "latitude": 22.5726,
            "longitude": 88.3639,
            "timezone": "Asia/Kolkata",
        },
    )

    # Turn 1: Banglish marriage question
    c1 = client.post("/api/ai/chat", headers=h1, json={"message": "Amar biye kobe hobe?"})
    assert c1.status_code == 200
    r1 = c1.json()
    conv_id = r1["conversation"]["id"]
    assert r1["assistant_message"]["detected_language"] == "banglish"
    assert "7th House" in r1["assistant_message"]["content"]
    assert "Venus" in r1["assistant_message"]["content"]
    assert "Mahadasha" in r1["assistant_message"]["content"]
    assert "traditional" in r1["assistant_message"]["content"].lower()

    # Turn 2: Follow-up context ("Love marriage hobe naki arranged?")
    c2 = client.post(
        "/api/ai/chat",
        headers=h1,
        json={"conversation_id": conv_id, "message": "Love marriage hobe naki arranged?"},
    )
    assert c2.status_code == 200
    r2 = c2.json()
    assert r2["conversation"]["topic_context"] == "marriage"
    assert "5th House" in r2["assistant_message"]["content"]

    # Turn 3: Bengali script marriage question (topic-specific!)
    c3 = client.post("/api/ai/chat", headers=h1, json={"message": "আমার বিয়ে কবে হবে?"})
    assert c3.status_code == 200
    assert c3.json()["assistant_message"]["detected_language"] == "bengali"
    assert "সপ্তম ভাব" in c3.json()["assistant_message"]["content"]

    # Turn 4: Hinglish career question
    c4 = client.post("/api/ai/chat", headers=h1, json={"message": "Mera career aur naukri kaisi rahegi?"})
    assert c4.status_code == 200
    assert c4.json()["assistant_message"]["detected_language"] == "hinglish"
    assert "10th House" in c4.json()["assistant_message"]["content"]

    # Turn 5: Hindi script finance question
    c5 = client.post("/api/ai/chat", headers=h1, json={"message": "मेरी आर्थिक और धन स्थिति कैसी रहेगी?"})
    assert c5.status_code == 200
    assert c5.json()["assistant_message"]["detected_language"] == "hindi"
    assert "द्वितीयेश" in c5.json()["assistant_message"]["content"]

    # User B registers and CANNOT access User A's conversation
    u2 = client.post(
        "/api/auth/register",
        json={
            "full_name": "Other User",
            "email": "other@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    ).json()
    h2 = {"Authorization": f"Bearer {u2['access_token']}"}
    leak_check = client.get(f"/api/ai/conversations/{conv_id}", headers=h2)
    assert leak_check.status_code == 404
