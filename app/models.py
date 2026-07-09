from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from sqlalchemy import String, JSON
from typing import List
from sqlalchemy.types import JSON
from app.database import Base

class ChatSessions(Base):
    __tablename__ = 'chatsessions'

    session_id: Mapped[str] = mapped_column(primary_key=True)
    keyword: Mapped[str] = mapped_column(String(30), nullable = False)
    chunk_ids: Mapped[List[str]] = mapped_column(JSON)
    chat_history: Mapped[list[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now())

class ChatRequest(Base):
    __tablename__ = 'chatrequests'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("chatsessions.session_id"))
    user_message: Mapped[str] = mapped_column(String(255), nullable = False)