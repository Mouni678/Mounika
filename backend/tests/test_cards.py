def _first_col_id(client, auth_headers):
    return client.get("/api/board", headers=auth_headers).json()["columns"][0]["id"]


def test_create_card(client, auth_headers):
    col_id = _first_col_id(client, auth_headers)

    res = client.post(
        "/api/cards",
        json={"column_id": col_id, "title": "New card", "details": "Some details"},
        headers=auth_headers,
    )
    assert res.status_code == 201
    card = res.json()
    assert card["title"] == "New card"
    assert card["details"] == "Some details"

    board = client.get("/api/board", headers=auth_headers).json()
    assert card["id"] in board["columns"][0]["card_ids"]


def test_create_card_default_details(client, auth_headers):
    col_id = _first_col_id(client, auth_headers)

    res = client.post(
        "/api/cards",
        json={"column_id": col_id, "title": "Minimal"},
        headers=auth_headers,
    )
    assert res.status_code == 201
    assert res.json()["details"] == "No details yet."


def test_create_card_unknown_column(client, auth_headers):
    res = client.post(
        "/api/cards",
        json={"column_id": "nonexistent", "title": "X"},
        headers=auth_headers,
    )
    assert res.status_code == 404


def test_update_card(client, auth_headers):
    col_id = _first_col_id(client, auth_headers)
    card_id = client.post(
        "/api/cards",
        json={"column_id": col_id, "title": "Original", "details": "Old details"},
        headers=auth_headers,
    ).json()["id"]

    res = client.patch(
        f"/api/cards/{card_id}",
        json={"title": "Updated"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    updated = res.json()
    assert updated["title"] == "Updated"
    assert updated["details"] == "Old details"  # unchanged


def test_update_card_not_found(client, auth_headers):
    res = client.patch(
        "/api/cards/nonexistent",
        json={"title": "X"},
        headers=auth_headers,
    )
    assert res.status_code == 404


def test_delete_card(client, auth_headers):
    col_id = _first_col_id(client, auth_headers)
    card_id = client.post(
        "/api/cards",
        json={"column_id": col_id, "title": "To delete"},
        headers=auth_headers,
    ).json()["id"]

    res = client.delete(f"/api/cards/{card_id}", headers=auth_headers)
    assert res.status_code == 204

    board = client.get("/api/board", headers=auth_headers).json()
    assert card_id not in board["cards"]


def test_delete_card_not_found(client, auth_headers):
    res = client.delete("/api/cards/nonexistent", headers=auth_headers)
    assert res.status_code == 404


def test_move_card_to_another_column(client, auth_headers):
    board = client.get("/api/board", headers=auth_headers).json()
    src_col_id = board["columns"][0]["id"]
    dst_col_id = board["columns"][1]["id"]

    card_id = client.post(
        "/api/cards",
        json={"column_id": src_col_id, "title": "Moveable"},
        headers=auth_headers,
    ).json()["id"]

    res = client.post(
        f"/api/cards/{card_id}/move",
        json={"column_id": dst_col_id, "position": 0},
        headers=auth_headers,
    )
    assert res.status_code == 200

    board2 = client.get("/api/board", headers=auth_headers).json()
    dst_col = next(c for c in board2["columns"] if c["id"] == dst_col_id)
    src_col = next(c for c in board2["columns"] if c["id"] == src_col_id)
    assert card_id in dst_col["card_ids"]
    assert card_id not in src_col["card_ids"]


def test_move_card_unknown_target_column(client, auth_headers):
    col_id = _first_col_id(client, auth_headers)
    card_id = client.post(
        "/api/cards",
        json={"column_id": col_id, "title": "Stranded"},
        headers=auth_headers,
    ).json()["id"]

    res = client.post(
        f"/api/cards/{card_id}/move",
        json={"column_id": "nonexistent", "position": 0},
        headers=auth_headers,
    )
    assert res.status_code == 404
