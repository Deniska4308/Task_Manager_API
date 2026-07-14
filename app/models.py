from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, func, Boolean, ForeignKey, UniqueConstraint, false
from typing import Optional, List
from datetime import datetime

from app.database import Base

class User(Base):
    """SQLAlchemy model"""
    __tablename__ = "user_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    role: Mapped[str] = mapped_column(String(60), nullable=False, server_default="user")
    email: Mapped[Optional[str]] = mapped_column(String(90), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    user_avatar: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    tasks: Mapped[List["Task"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class Task(Base):
    """SQLAlchemy model"""
    __tablename__ = "task_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(90))
    description: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(64))
    status: Mapped[bool] = mapped_column(Boolean, server_default=false())
    user_id: Mapped[int] = mapped_column(ForeignKey("user_table.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="tasks")

    __table_args__ = (
        UniqueConstraint("title", "user_id"),
    )
