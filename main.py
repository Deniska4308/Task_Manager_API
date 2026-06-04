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
from sqlalchemy import String, DateTime, func, Boolean, Integer, ForeignKey, UniqueConstraint, false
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

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password_hash: Optional[str] = None

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: Optional[str] = None
    status: bool
    user_id: int
    created_at: datetime

class TaskPost(BaseModel):
    title: str
    description: Optional[str]
    category: Optional[str] = None
    user_id: int

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[bool] = None

#fastAPI
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import select
app = FastAPI()


@app.get("/")
async def main():
    return "hello wordld"

@app.on_event("startup")
async def on_startup():
    await init_db()

#CRUD для юзера

@app.post("/api/user", response_model=UserOut, tags=["User"])
async def post_user(new_user: UserPost, db: AsyncSession = Depends(get_db)):
    db_user = User(username=new_user.username, email=new_user.email, password_hash=new_user.password_hash)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

@app.get("/api/user", response_model=List[UserOut], tags=["User"])
async def get_all_users(skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).offset(skip).limit(limit))
    db_users =result.scalars().all()
    return db_users

@app.get("/api/user/{uid}", response_model=UserOut, tags=["User"])
async def get_user(uid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == uid))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/api/user/{uid}", response_model=UserOut, tags=["User"])
async def update_user(upUser: UserUpdate, uid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == uid))
    db_user = result.scalars().first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    db_user.username = upUser.username if upUser.username is not None else db_user.username
    db_user.email = upUser.email if upUser.email is not None else db_user.email
    db_user.password_hash = upUser.password_hash if upUser.password_hash is not None else db_user.password_hash

    await db.commit()
    await db.refresh(db_user)
    return db_user

@app.delete("/api/user/{uid}", response_model=UserOut, tags=["User"])
async def delete_user(uid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == uid))
    db_user = result.scalars().first()
    await db.delete(db_user)
    await db.commit()
    return db_user

@app.post("/api/task", response_model=TaskOut, tags=["Task"])
async def task_post(new_task: TaskPost, db: AsyncSession = Depends(get_db)):
    db_task = Task(title=new_task.title, description=new_task.description, category=new_task.category, user_id=new_task.user_id)
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

@app.get("/api/task", response_model=List[TaskOut], tags=["Task"])
async def get_all_tasks(skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).offset(skip).limit(limit))
    db_tasks = result.scalars().all()
    return db_tasks

@app.get("/api/task/{eid}", response_model=TaskOut, tags=["Task"])
async def get_task(eid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid))
    db_task = result.scalars().first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    return db_task

@app.get("/api/usertasks/{uid}", response_model=List[TaskOut], tags=["Task"])
async def get_tasks_for_user(uid: int, skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.user_id == uid).offset(skip).limit(limit))
    tasks_list = result.scalars().all()
    if not tasks_list:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_list


@app.put("/api/task/{eid}", response_model=TaskOut, tags=["Task"])
async def update_task(eid: int, up_task: TaskUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid))
    db_task = result.scalars().first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_task.title = up_task.title if up_task.title is not None else db_task.title
    db_task.description = up_task.description if up_task.description is not None else db_task.description
    db_task.category = up_task.category if up_task.category is not None else db_task.category
    db_task.status = up_task.status if up_task.status is not None else db_task.status

    await db.commit()
    await db.refresh(db_task)
    return db_task

@app.delete("/api/task/{eid}", tags=["Task"])
async def delete_task(eid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid))
    db_task = result.scalars().first()

    await db.delete(db_task)
    await db.commit()
    return db_task
