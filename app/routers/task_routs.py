from app.models import Task
from app.database import get_db, AsyncSession
from app.schemas import TaskPost, TaskUpdate, TaskOut

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from typing import List

router = APIRouter(
    tags=['Task'],
    prefix="/api"
)

@router.post("/task", response_model=TaskOut)
async def task_post(new_task: TaskPost, db: AsyncSession = Depends(get_db)):
    db_task = Task(title=new_task.title, description=new_task.description, category=new_task.category, user_id=new_task.user_id)
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

@router.get("/tasks", response_model=List[TaskOut])
async def get_all_tasks(skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).offset(skip).limit(limit))
    db_tasks = result.scalars().all()
    return db_tasks

@router.get("/task/{eid}", response_model=TaskOut)
async def get_task(eid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid))
    db_task = result.scalars().first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    return db_task

@router.get("/usertasks/{uid}", response_model=List[TaskOut])
async def get_tasks_for_user(uid: int, skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.user_id == uid).offset(skip).limit(limit))
    tasks_list = result.scalars().all()
    if not tasks_list:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_list


@router.put("/task/{eid}", response_model=TaskOut)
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

@router.delete("/task/{eid}", response_model=TaskOut)
async def delete_task(eid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid))
    db_task = result.scalars().first()

    await db.delete(db_task)
    await db.commit()
    return db_task

