import sqlite3

from fastapi import HTTPException


def get_user_board_id(username: str, conn: sqlite3.Connection) -> int:
    row = conn.execute(
        """
        SELECT b.id FROM boards b
        JOIN users u ON u.id = b.user_id
        WHERE u.username = ?
        """,
        (username,),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Board not found")
    return row["id"]


def fetch_board(board_id: int, conn: sqlite3.Connection) -> dict:
    cols = conn.execute(
        "SELECT id, title FROM columns WHERE board_id = ? ORDER BY position",
        (board_id,),
    ).fetchall()

    columns = []
    cards: dict = {}

    for col in cols:
        card_rows = conn.execute(
            "SELECT id, title, details FROM cards WHERE column_id = ? ORDER BY position",
            (col["id"],),
        ).fetchall()
        card_ids = []
        for card in card_rows:
            card_ids.append(card["id"])
            cards[card["id"]] = {
                "id": card["id"],
                "title": card["title"],
                "details": card["details"],
            }
        columns.append({"id": col["id"], "title": col["title"], "card_ids": card_ids})

    return {"columns": columns, "cards": cards}
