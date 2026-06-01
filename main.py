#двіжуха з дб---------------------------------------
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
DATABASE_URL = "sqlite+aiosqlite:///./app.db"

engine = create_async_engine(DATABASE_URL, echo=True) #рбимо рушій
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=True) #робимо сесію з допомогоб рушія


Base = declarative_base()

async def get_db():
    db = AsyncSessionLocal()
    try:
        yield db
    finally:
        await db.close()

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

#схеми для бд
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, func, Boolean, Integer, ForeignKey, UniqueConstraint
from typing import Optional, List

from datetime import datetime


class User(Base):
    """SQLAlchemy model"""
    __tablename__ = "user_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    email: Mapped[Optional[str]] = mapped_column(String(90), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    tasks: Mapped[List["Task"]] = relationship(back_populates="user")

class Task(Base):
    """SQLAlchemy model"""
    __tablename__ = "task_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(90))
    description: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    category: Mapped[str] = mapped_column(String(64))
    status: Mapped[bool] = mapped_column(Boolean)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_table.id"))

    user: Mapped["User"] = relationship(back_populates="tasks")

    __table_args__ = (
        UniqueConstraint("title", "user_id"),
    )

#Pydantic схеми
from pydantic import BaseModel

class UserOut(BaseModel):
    id: int
    username: str
    email: Optional[str]
    password_hash: str
    created_at: datetime

class UserPost(BaseModel):
    username: str
    email: Optional[str]
    password_hash: str

#fastAPI
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select
app = FastAPI()


@app.get("/")
async def main():
    return "hello wordld"

@app.on_event("startup")
async def on_startup():
    await init_db()

#CRUD для юзера

@app.post("/api/user", response_model=UserOut)
async def postUser(new_user: UserPost, db: AsyncSession = Depends(get_db)):
    db_user = User(username=new_user.username, email=new_user.email, password_hash=new_user.password_hash)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

@app.get("/api/user/{uid}", response_model=UserOut)
async def getUser(uid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == uid))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
