from app.models import Task, User
from app.database import get_db, AsyncSession
from app.schemas import TaskPost, TaskUpdate, TaskOut
from app.security import TokenPayload, authx

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from typing import List, Optional

router = APIRouter(
    tags=['Task'],
    prefix="/api"
)

@router.post("/task", response_model=TaskOut)
async def task_post(new_task: TaskPost, payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == payload.sub))
    db_user = result.scalars().first()

    if db_user.role != "admin":
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    db_task = Task(title=new_task.title, description=new_task.description, category=new_task.category, user_id=new_task.user_id)
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

@router.get("/tasks", response_model=List[TaskOut])
async def get_all_tasks(skip: int = Query(0, ge=0),
                        limit: int = Query(5, ge=1, le=100),
                        status: Optional[bool] = None,
                        uid: Optional[int] = None,
                        payload: TokenPayload = Depends(authx.access_token_required),
                        db: AsyncSession = Depends(get_db)
                        ):
    user_result = await db.execute(select(User).where(User.id == payload.sub))
    db_user = user_result.scalars().first()

    if db_user.role != "admin":
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    query = select(Task)

    if uid is not None:
        query = query.where(Task.user_id == uid)

    if status is not None:
        query = query.where(Task.status == status)

    result = await db.execute(query.offset(skip).limit(limit))
    db_tasks = result.scalars().all()
    return db_tasks


@router.put("/task", response_model=TaskOut)
async def update_task(eid: int, up_task: TaskUpdate, payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    user_result = await db.execute(select(User).where(User.id == payload.sub))
    db_user = user_result.scalars().first()

    if db_user.role != "admin":
        raise HTTPException(status_code=403, detail="Insufficient permissions")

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

@router.delete("/task", response_model=TaskOut)
async def delete_task(eid: int, payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    user_result = await db.execute(select(User).where(User.id == payload.sub))
    db_user = user_result.scalars().first()

    if db_user.role != "admin":
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    result = await db.execute(select(Task).where(Task.id == eid))
    db_task = result.scalars().first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    await db.delete(db_task)
    await db.commit()
    return db_task

