import sqlite3
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.database import get_db
from app.models import CardModel, CreateCardRequest, MoveCardRequest, UpdateCardRequest
from app.services.board import get_user_board_id

router = APIRouter(prefix="/api/cards", tags=["cards"])


@router.post("", response_model=CardModel, status_code=201)
def create_card(
    body: CreateCardRequest,
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    board_id = get_user_board_id(username, conn)

    col = conn.execute(
        "SELECT id FROM columns WHERE id = ? AND board_id = ?", (body.column_id, board_id)
    ).fetchone()
    if not col:
        raise HTTPException(status_code=404, detail="Column not found")

    max_pos = conn.execute(
        "SELECT COALESCE(MAX(position), -1) FROM cards WHERE column_id = ?",
        (body.column_id,),
    ).fetchone()[0]

    card_id = str(uuid.uuid4())
    details = body.details or "No details yet."
    conn.execute(
        "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
        (card_id, body.column_id, body.title, details, max_pos + 1),
    )
    conn.commit()
    return CardModel(id=card_id, title=body.title, details=details)


@router.patch("/{card_id}", response_model=CardModel)
def update_card(
    card_id: str,
    body: UpdateCardRequest,
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    board_id = get_user_board_id(username, conn)

    card = conn.execute(
        """
        SELECT c.id, c.title, c.details FROM cards c
        JOIN columns col ON col.id = c.column_id
        WHERE c.id = ? AND col.board_id = ?
        """,
        (card_id, board_id),
    ).fetchone()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    new_title = body.title if body.title is not None else card["title"]
    new_details = body.details if body.details is not None else card["details"]
    conn.execute(
        "UPDATE cards SET title = ?, details = ? WHERE id = ?",
        (new_title, new_details, card_id),
    )
    conn.commit()
    return CardModel(id=card_id, title=new_title, details=new_details)


@router.delete("/{card_id}", status_code=204)
def delete_card(
    card_id: str,
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    board_id = get_user_board_id(username, conn)

    card = conn.execute(
        """
        SELECT c.id FROM cards c
        JOIN columns col ON col.id = c.column_id
        WHERE c.id = ? AND col.board_id = ?
        """,
        (card_id, board_id),
    ).fetchone()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    conn.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    conn.commit()


@router.post("/{card_id}/move", response_model=CardModel)
def move_card(
    card_id: str,
    body: MoveCardRequest,
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    board_id = get_user_board_id(username, conn)

    card = conn.execute(
        """
        SELECT c.id, c.title, c.details FROM cards c
        JOIN columns col ON col.id = c.column_id
        WHERE c.id = ? AND col.board_id = ?
        """,
        (card_id, board_id),
    ).fetchone()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    target_col = conn.execute(
        "SELECT id FROM columns WHERE id = ? AND board_id = ?", (body.column_id, board_id)
    ).fetchone()
    if not target_col:
        raise HTTPException(status_code=404, detail="Target column not found")

    conn.execute(
        "UPDATE cards SET position = position + 1 WHERE column_id = ? AND position >= ?",
        (body.column_id, body.position),
    )
    conn.execute(
        "UPDATE cards SET column_id = ?, position = ? WHERE id = ?",
        (body.column_id, body.position, card_id),
    )
    conn.commit()
    return CardModel(id=card_id, title=card["title"], details=card["details"])
