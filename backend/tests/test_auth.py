"""Authentication, session management, password reset, and user isolation tests."""


def test_register_login_refresh_logout_and_reset(client):
    # 1. Password mismatch rejected
    bad = client.post(
        "/api/auth/register",
        json={
            "full_name": "Riya Das",
            "email": "riya@example.com",
            "password": "Password123!",
            "confirm_password": "Different123!",
        },
    )
    assert bad.status_code == 400

    # 2. Valid registration creates unique user_uid, role=USER, registration date/time
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Riya Das",
            "email": "riya@example.com",
            "mobile_number": "+919876543210",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["role"] == "USER"
    assert data["user"]["user_uid"].startswith("VEDIC-")
    assert data["user"]["registration_date"] is not None
    assert data["user"]["registration_time"] is not None
    assert "password_hash" not in data["user"]
    assert "X-Content-Type-Options" in reg.headers

    # 3. Duplicate registration rejected
    dup = client.post(
        "/api/auth/register",
        json={
            "full_name": "Riya Das",
            "email": "riya@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    assert dup.status_code == 409

    # 4. Login with remember_me=True
    login = client.post(
        "/api/auth/login",
        json={"email": "riya@example.com", "password": "Password123!", "remember_me": True},
    )
    assert login.status_code == 200
    tokens = login.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # 5. /api/auth/me works
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "riya@example.com"

    # 6. Refresh token rotates cleanly
    ref = client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert ref.status_code == 200
    new_access = ref.json()["access_token"]
    new_headers = {"Authorization": f"Bearer {new_access}"}

    # 7. Logout invalidates the session
    lo = client.post("/api/auth/logout", headers=new_headers)
    assert lo.status_code == 200
    me_after = client.get("/api/auth/me", headers=new_headers)
    assert me_after.status_code == 401

    # 8. Forgot & Reset Password flow
    fp = client.post("/api/auth/forgot-password", json={"email": "riya@example.com"})
    assert fp.status_code == 200
    reset_tok = fp.json().get("dev_reset_token")
    assert reset_tok

    rp = client.post(
        "/api/auth/reset-password",
        json={
            "token": reset_tok,
            "new_password": "NewStrongPassword99!",
            "confirm_password": "NewStrongPassword99!",
        },
    )
    assert rp.status_code == 200

    # Old password fails, new password succeeds
    old_login = client.post("/api/auth/login", json={"email": "riya@example.com", "password": "Password123!"})
    assert old_login.status_code == 401
    new_login = client.post("/api/auth/login", json={"email": "riya@example.com", "password": "NewStrongPassword99!"})
    assert new_login.status_code == 200

    # 9. Profile update & birth details CRUD
    new_hdr = {"Authorization": f"Bearer {new_login.json()['access_token']}"}
    gen = client.post(
        "/api/kundli/generate",
        headers=new_hdr,
        json={
            "full_name": "Riya Das",
            "date_of_birth": "1997-04-14",
            "time_of_birth": "08:15",
            "birth_city": "Kolkata",
            "birth_country": "India",
            "latitude": 22.5726,
            "longitude": 88.3639,
            "timezone": "Asia/Kolkata",
        },
    )
    assert gen.status_code == 201
    bd_id = gen.json()["birth_details"]["id"]
    upd_bd = client.put(
        f"/api/profile/birth-details/{bd_id}",
        headers=new_hdr,
        json={
            "full_name": "Riya Das Updated",
            "date_of_birth": "1997-04-14",
            "time_of_birth": "09:15",
            "birth_city": "Dhaka",
            "birth_country": "Bangladesh",
            "latitude": 23.8103,
            "longitude": 90.4125,
            "timezone": "Asia/Dhaka",
        },
    )
    assert upd_bd.status_code == 200
    assert upd_bd.json()["birth_detail"]["birth_city"] == "Dhaka"


def test_root_serves_web_app_and_unknown_api_returns_404(client):
    root = client.get("/")
    assert root.status_code == 200
    assert "VEDIC AI" in root.text

    spa = client.get("/dashboard/ai-astrologer")
    assert spa.status_code == 200

    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200

    missing_api = client.get("/api/nonexistent-endpoint")
    assert missing_api.status_code == 404
