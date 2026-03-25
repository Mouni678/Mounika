def test_get_board_returns_five_columns(client, auth_headers):
    res = client.get("/api/board", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["columns"]) == 5
    assert isinstance(data["cards"], dict)


def test_get_board_column_titles(client, auth_headers):
    data = client.get("/api/board", headers=auth_headers).json()
    titles = [c["title"] for c in data["columns"]]
    assert titles == ["Backlog", "Discovery", "In Progress", "Review", "Done"]


def test_rename_column(client, auth_headers):
    board = client.get("/api/board", headers=auth_headers).json()
    col_id = board["columns"][0]["id"]

    res = client.patch(
        f"/api/columns/{col_id}",
        json={"title": "Renamed"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["title"] == "Renamed"

    # Confirm persisted
    board2 = client.get("/api/board", headers=auth_headers).json()
    assert board2["columns"][0]["title"] == "Renamed"


def test_rename_column_not_found(client, auth_headers):
    res = client.patch(
        "/api/columns/nonexistent",
        json={"title": "X"},
        headers=auth_headers,
    )
    assert res.status_code == 404
