def test_register_returns_token_and_user(client):
    r = client.post("/auth/register",
                    json={"email": "Ahmed@Example.com", "password": "secret123", "name": "Ahmed"})
    assert r.status_code == 201
    body = r.json()
    assert body["access_token"]
    assert body["user"] == {"id": 1, "email": "ahmed@example.com", "name": "Ahmed",
                            "language": "ar"}


def test_register_duplicate_email(client, auth_header):
    r = client.post("/auth/register",
                    json={"email": "test@example.com", "password": "secret123", "name": "X"})
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "email_taken"


def test_register_validation(client):
    r = client.post("/auth/register", json={"email": "bad", "password": "short", "name": ""})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_login_and_wrong_password(client, auth_header):
    ok = client.post("/auth/login", json={"email": "test@example.com", "password": "secret123"})
    assert ok.status_code == 200 and ok.json()["access_token"]
    bad = client.post("/auth/login", json={"email": "test@example.com", "password": "nope1234"})
    assert bad.status_code == 401
    assert bad.json()["error"]["code"] == "invalid_credentials"


def test_me(client, auth_header):
    r = client.get("/auth/me", headers=auth_header)
    assert r.status_code == 200
    assert r.json()["email"] == "test@example.com"


def test_me_requires_token(client):
    r = client.get("/auth/me")
    assert r.status_code == 401
    assert r.json() == {"error": {"code": "unauthorized", "message": "Not authenticated"}}


def test_me_rejects_bad_token(client):
    r = client.get("/auth/me", headers={"Authorization": "Bearer not-a-token"})
    assert r.status_code == 401


def test_profile_defaults(client, auth_header):
    r = client.get("/profile", headers=auth_header)
    assert r.status_code == 200
    assert r.json() == {"monthly_income": 0, "monthly_essentials": 0, "currency": "EGP",
                        "goal": "cheapest", "onboarding_done": False}


def test_profile_create_and_update(client, auth_header):
    r = client.put("/profile", headers=auth_header,
                   json={"monthly_income": 15000, "monthly_essentials": 6000})
    assert r.status_code == 200
    assert r.json()["onboarding_done"] is True
    r = client.put("/profile", headers=auth_header,
                   json={"monthly_income": 18000, "monthly_essentials": 6500})
    assert r.json()["monthly_income"] == 18000
    assert client.get("/profile", headers=auth_header).json()["monthly_essentials"] == 6500


def test_profile_goal_is_saved_and_validated(client, auth_header):
    body = {"monthly_income": 15000, "monthly_essentials": 6000}
    r = client.put("/profile", headers=auth_header, json={**body, "goal": "fastest"})
    assert r.json()["goal"] == "fastest"
    assert client.get("/profile", headers=auth_header).json()["goal"] == "fastest"
    r = client.put("/profile", headers=auth_header, json={**body, "goal": "quickest"})
    assert r.status_code == 422


def test_profile_validation(client, auth_header):
    r = client.put("/profile", headers=auth_header,
                   json={"monthly_income": 0, "monthly_essentials": 100})
    assert r.status_code == 422
    r = client.put("/profile", headers=auth_header,
                   json={"monthly_income": 1000, "monthly_essentials": -1})
    assert r.status_code == 422


def test_profile_requires_auth(client):
    assert client.get("/profile").status_code == 401


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}
