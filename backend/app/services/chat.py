import json
import sqlite3
import uuid

from openai import OpenAI

import app.config as config

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_card",
            "description": "Create a new card in a column.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column_title": {"type": "string", "description": "Title of the destination column"},
                    "title": {"type": "string", "description": "Card title"},
                    "details": {"type": "string", "description": "Card details or description"},
                },
                "required": ["column_title", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "move_card",
            "description": "Move a card to a different column.",
            "parameters": {
                "type": "object",
                "properties": {
                    "card_title": {"type": "string", "description": "Title of the card to move"},
                    "target_column_title": {"type": "string", "description": "Title of the destination column"},
                },
                "required": ["card_title", "target_column_title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_card",
            "description": "Edit a card's title or details.",
            "parameters": {
                "type": "object",
                "properties": {
                    "card_title": {"type": "string", "description": "Current title of the card"},
                    "new_title": {"type": "string", "description": "New title (omit to keep unchanged)"},
                    "new_details": {"type": "string", "description": "New details (omit to keep unchanged)"},
                },
                "required": ["card_title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_card",
            "description": "Delete a card from the board.",
            "parameters": {
                "type": "object",
                "properties": {
                    "card_title": {"type": "string", "description": "Title of the card to delete"},
                },
                "required": ["card_title"],
            },
        },
    },
]


def execute_tool(
    tool_name: str, args: dict, board_id: int, conn: sqlite3.Connection
) -> str:
    if tool_name == "create_card":
        col = conn.execute(
            "SELECT id FROM columns WHERE board_id = ? AND LOWER(title) = LOWER(?)",
            (board_id, args["column_title"]),
        ).fetchone()
        if not col:
            return f"Column '{args['column_title']}' not found."
        max_pos = conn.execute(
            "SELECT COALESCE(MAX(position), -1) FROM cards WHERE column_id = ?",
            (col["id"],),
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), col["id"], args["title"], args.get("details", ""), max_pos + 1),
        )
        conn.commit()
        return f"Created card '{args['title']}' in '{args['column_title']}'."

    if tool_name == "move_card":
        card = conn.execute(
            """
            SELECT c.id FROM cards c
            JOIN columns col ON col.id = c.column_id
            WHERE col.board_id = ? AND LOWER(c.title) = LOWER(?)
            """,
            (board_id, args["card_title"]),
        ).fetchone()
        target = conn.execute(
            "SELECT id FROM columns WHERE board_id = ? AND LOWER(title) = LOWER(?)",
            (board_id, args["target_column_title"]),
        ).fetchone()
        if not card or not target:
            return "Card or column not found."
        max_pos = conn.execute(
            "SELECT COALESCE(MAX(position), -1) FROM cards WHERE column_id = ?",
            (target["id"],),
        ).fetchone()[0]
        conn.execute(
            "UPDATE cards SET column_id = ?, position = ? WHERE id = ?",
            (target["id"], max_pos + 1, card["id"]),
        )
        conn.commit()
        return f"Moved '{args['card_title']}' to '{args['target_column_title']}'."

    if tool_name == "update_card":
        card = conn.execute(
            """
            SELECT c.id, c.title, c.details FROM cards c
            JOIN columns col ON col.id = c.column_id
            WHERE col.board_id = ? AND LOWER(c.title) = LOWER(?)
            """,
            (board_id, args["card_title"]),
        ).fetchone()
        if not card:
            return f"Card '{args['card_title']}' not found."
        conn.execute(
            "UPDATE cards SET title = ?, details = ? WHERE id = ?",
            (
                args.get("new_title", card["title"]),
                args.get("new_details", card["details"]),
                card["id"],
            ),
        )
        conn.commit()
        return f"Updated card '{args['card_title']}'."

    if tool_name == "delete_card":
        card = conn.execute(
            """
            SELECT c.id FROM cards c
            JOIN columns col ON col.id = c.column_id
            WHERE col.board_id = ? AND LOWER(c.title) = LOWER(?)
            """,
            (board_id, args["card_title"]),
        ).fetchone()
        if not card:
            return f"Card '{args['card_title']}' not found."
        conn.execute("DELETE FROM cards WHERE id = ?", (card["id"],))
        conn.commit()
        return f"Deleted '{args['card_title']}'."

    return "Unknown tool."


def run_chat(
    message: str,
    history: list[dict],
    board_state: dict,
    board_id: int,
    conn: sqlite3.Connection,
) -> str:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=config.OPENROUTER_API_KEY,
    )

    system_prompt = (
        "You are a helpful assistant for a Kanban board.\n\n"
        f"Current board state:\n{json.dumps(board_state, indent=2)}\n\n"
        "You can create, move, update, or delete cards using the available tools. "
        "After performing actions, summarise what you did in plain language."
    )

    messages: list[dict] = [{"role": "system", "content": system_prompt}]
    messages += history
    messages.append({"role": "user", "content": message})

    while True:
        response = client.chat.completions.create(
            model=config.AI_MODEL,
            messages=messages,
            tools=TOOLS,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content or ""

        messages.append(msg)
        for tc in msg.tool_calls:
            result = execute_tool(
                tc.function.name,
                json.loads(tc.function.arguments),
                board_id,
                conn,
            )
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
