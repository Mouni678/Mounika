import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

import app.config as config
from app.auth import get_current_user
from app.database import get_db
from app.models import ChatRequest, ChatResponse
from app.services.board import fetch_board, get_user_board_id
from app.services.chat import run_chat

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    username: Annotated[str, Depends(get_current_user)],
    conn: Annotated[sqlite3.Connection, Depends(get_db)],
):
    if not config.OPENROUTER_API_KEY:
        raise HTTPException(status_code=503, detail="AI not configured")

    board_id = get_user_board_id(username, conn)
    board_state = fetch_board(board_id, conn)
    history = [{"role": m.role, "content": m.content} for m in body.history]
    reply = run_chat(body.message, history, board_state, board_id, conn)
    return ChatResponse(reply=reply)
