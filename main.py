#двіжуха з дб---------------------------------------
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
DATABASE_URL = "sqlite+aisqlite:///./database.db"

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
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, func, Boolean, Integer
from typing import Optional

class User(Base):
    __tableame__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    email: Mapped[Optional[str]] = mapped_column(String(90), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Task(Base):
    __tablename__ = "task"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(90), unique=True)
    description: Mapped[str] = mapped_column(String(512), nullable=True)
    category: Mapped[str] = mapped_column(String(64))
    status: Mapped[bool] = mapped_column(Boolean)
    user_id = mapped_column()