"""Admin RBAC, Analytics, User Management, Activity Tracking, and Privacy Tests."""
from tests.conftest import create_seeded_account


def test_rbac_admin_analytics_and_privacy(client, db_session):
    create_seeded_account(db_session, "superadmin@example.com", "SUPER_ADMIN", "SuperSecret123!")
    create_seeded_account(db_session, "admin@example.com", "ADMIN", "AdminSecret123!")
    user = create_seeded_account(db_session, "normaluser@example.com", "USER", "UserSecret123!")

    u_res = client.post("/api/auth/login", json={"email": "normaluser@example.com", "password": "UserSecret123!"})
    assert u_res.status_code == 200, u_res.text
    u_tok = u_res.json()["access_token"]

    a_res = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "AdminSecret123!"})
    assert a_res.status_code == 200, a_res.text
    a_tok = a_res.json()["access_token"]

    s_res = client.post("/api/auth/login", json={"email": "superadmin@example.com", "password": "SuperSecret123!"})
    assert s_res.status_code == 200, s_res.text
    s_tok = s_res.json()["access_token"]

    u_hdr = {"Authorization": f"Bearer {u_tok}"}
    a_hdr = {"Authorization": f"Bearer {a_tok}"}
    s_hdr = {"Authorization": f"Bearer {s_tok}"}

    # 1. Normal USER cannot access admin endpoints
    assert client.get("/api/admin/dashboard", headers=u_hdr).status_code == 403
    assert client.get("/api/admin/users", headers=u_hdr).status_code == 403

    # 2. ADMIN can view dashboard, analytics, activity, and manage standard users
    dash = client.get("/api/admin/dashboard", headers=a_hdr)
    assert dash.status_code == 200
    assert dash.json()["stats"]["total_users"] >= 3

    users_res = client.get("/api/admin/users?search=normaluser", headers=a_hdr)
    assert users_res.status_code == 200
    user_row = users_res.json()["users"][0]
    assert "password_hash" not in user_row
    assert "reset_token_hash" not in user_row

    # Admin CANNOT access SUPER_ADMIN-only endpoints
    assert client.get("/api/admin/admins", headers=a_hdr).status_code == 403
    assert client.patch("/api/admin/settings", headers=a_hdr, json={"key": "site_name", "value": "X"}).status_code == 403

    # Admin CAN suspend a normal user and suspended user is blocked from login
    susp = client.patch(f"/api/admin/users/{user.id}/status", headers=a_hdr, json={"status": "SUSPENDED"})
    assert susp.status_code == 200
    blocked = client.post("/api/auth/login", json={"email": "normaluser@example.com", "password": "UserSecret123!"})
    assert blocked.status_code == 403

    # Reactivate user
    act = client.patch(f"/api/admin/users/{user.id}/status", headers=a_hdr, json={"status": "ACTIVE"})
    assert act.status_code == 200

    # CSV export works
    csv_res = client.get("/api/admin/users/export/csv", headers=a_hdr)
    assert csv_res.status_code == 200
    assert "User UID,Full Name,Email" in csv_res.text

    # Activity logs & analytics
    act_logs = client.get("/api/admin/activity", headers=a_hdr)
    assert act_logs.status_code == 200
    assert len(act_logs.json()["logs"]) >= 1

    an = client.get("/api/admin/analytics", headers=a_hdr)
    assert an.status_code == 200
    assert "daily_series" in an.json()

    # 3. SUPER_ADMIN can manage admins, settings, and audit logs
    admins = client.get("/api/admin/admins", headers=s_hdr)
    assert admins.status_code == 200
    assert len(admins.json()["admins"]) >= 2

    upd_set = client.patch("/api/admin/settings", headers=s_hdr, json={"key": "default_ayanamsa", "value": "LAHIRI"})
    assert upd_set.status_code == 200

    aud = client.get("/api/admin/audit-logs", headers=s_hdr)
    assert aud.status_code == 200
    assert len(aud.json()["audit_logs"]) >= 1
