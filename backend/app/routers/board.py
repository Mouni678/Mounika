import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.database import get_db
from app.models import BoardResponse, ColumnModel, RenameColumnRequest
from app.services.board import fetch_board, get_user_board_id

router = APIRouter(prefix="/api", tags=["board"])


@router.get("/board", response_model=BoardResponse)
def get_board(
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    board_id = get_user_board_id(username, conn)
    return fetch_board(board_id, conn)


@router.patch("/columns/{column_id}", response_model=ColumnModel)
def rename_column(
    column_id: str,
    body: RenameColumnRequest,
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    board_id = get_user_board_id(username, conn)

    col = conn.execute(
        "SELECT id FROM columns WHERE id = ? AND board_id = ?", (column_id, board_id)
    ).fetchone()
    if not col:
        raise HTTPException(status_code=404, detail="Column not found")

    conn.execute("UPDATE columns SET title = ? WHERE id = ?", (body.title, column_id))
    conn.commit()

    card_ids = [
        r["id"]
        for r in conn.execute(
            "SELECT id FROM cards WHERE column_id = ? ORDER BY position", (column_id,)
        ).fetchall()
    ]
    return ColumnModel(id=column_id, title=body.title, card_ids=card_ids)
