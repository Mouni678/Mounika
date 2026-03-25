def test_login_success(client):
    res = client.post(
        "/api/auth/login",
        data={"username": "user", "password": "password"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    res = client.post(
        "/api/auth/login",
        data={"username": "user", "password": "wrong"},
    )
    assert res.status_code == 401


def test_login_wrong_username(client):
    res = client.post(
        "/api/auth/login",
        data={"username": "nobody", "password": "password"},
    )
    assert res.status_code == 401


def test_board_requires_auth(client):
    res = client.get("/api/board")
    assert res.status_code == 401


def test_invalid_token_rejected(client):
    res = client.get("/api/board", headers={"Authorization": "Bearer not-a-real-token"})
    assert res.status_code == 401
