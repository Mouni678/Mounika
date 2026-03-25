from unittest.mock import MagicMock, patch


def test_chat_ai_not_configured(client, auth_headers, monkeypatch):
    import app.config as config
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "")

    res = client.post("/api/chat", json={"message": "hello"}, headers=auth_headers)
    assert res.status_code == 503


def test_chat_returns_reply(client, auth_headers, monkeypatch):
    import app.config as config
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Here is my reply."
    mock_response.choices[0].message.tool_calls = None

    with patch("app.services.chat.OpenAI") as mock_cls:
        mock_cls.return_value.chat.completions.create.return_value = mock_response
        res = client.post(
            "/api/chat",
            json={"message": "What cards do I have?"},
            headers=auth_headers,
        )

    assert res.status_code == 200
    assert res.json()["reply"] == "Here is my reply."


def test_chat_executes_tool_call_and_creates_card(client, auth_headers, monkeypatch):
    import app.config as config
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "test-key")

    board = client.get("/api/board", headers=auth_headers).json()
    first_col_title = board["columns"][0]["title"]

    tool_call = MagicMock()
    tool_call.id = "call_1"
    tool_call.function.name = "create_card"
    tool_call.function.arguments = (
        f'{{"column_title": "{first_col_title}", "title": "AI card", "details": "from AI"}}'
    )

    first_response = MagicMock()
    first_response.choices[0].message.tool_calls = [tool_call]
    first_response.choices[0].message.content = None

    second_response = MagicMock()
    second_response.choices[0].message.tool_calls = None
    second_response.choices[0].message.content = "I created the card."

    with patch("app.services.chat.OpenAI") as mock_cls:
        mock_cls.return_value.chat.completions.create.side_effect = [
            first_response,
            second_response,
        ]
        res = client.post(
            "/api/chat",
            json={"message": "Create a card called AI card"},
            headers=auth_headers,
        )

    assert res.status_code == 200
    assert res.json()["reply"] == "I created the card."

    board2 = client.get("/api/board", headers=auth_headers).json()
    titles = [c["title"] for c in board2["cards"].values()]
    assert "AI card" in titles


def test_chat_passes_history(client, auth_headers, monkeypatch):
    import app.config as config
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Got it."
    mock_response.choices[0].message.tool_calls = None

    captured = {}

    def capture_call(**kwargs):
        captured["messages"] = kwargs["messages"]
        return mock_response

    with patch("app.services.chat.OpenAI") as mock_cls:
        mock_cls.return_value.chat.completions.create.side_effect = capture_call
        client.post(
            "/api/chat",
            json={
                "message": "Follow-up",
                "history": [
                    {"role": "user", "content": "Previous message"},
                    {"role": "assistant", "content": "Previous reply"},
                ],
            },
            headers=auth_headers,
        )

    roles = [m["role"] for m in captured["messages"]]
    assert roles == ["system", "user", "assistant", "user"]
