from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from typing import List, Optional

from app.schemas import TaskOut, TaskPost, TaskPostUser, TaskUpdate
from app.database import get_db, AsyncSession
from app.models import Task
from  app.security import authx, TokenPayload


router = APIRouter(
    prefix="/me",
    tags=["Secure for user"]
)



@router.get("/task", response_model=List[TaskOut])
async def get_tasks_for_me(status: Optional[bool] = None,
                           category: Optional[str] = None,
                           skip: int = Query(0, ge=0),
                           limit: int = Query(10, ge=0, le=100),
                           db: AsyncSession = Depends(get_db),
                           payload: TokenPayload = Depends(authx.access_token_required)
                           ):

    query = select(Task).where(Task.user_id == payload.sub)

    if status is not None:
        query = query.where(Task.status == status)

    if category is not None:
        query = query.where(Task.category == category)

    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()

@router.delete("/task", response_model=TaskOut)
async def delete_tasks_for_me(eid: int, payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid,Task.user_id == payload.sub))
    user_tasks = result.scalars().first()

    if not user_tasks:
        raise HTTPException(status_code=404, detail='Task not found')

    await db.delete(user_tasks)
    await db.commit()
    return user_tasks

@router.post("/task", response_model=TaskOut)
async def post_tasks_for_me(new_task: TaskPostUser, payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    user_task = Task(title=new_task.title, description=new_task.description, category=new_task.category, user_id=payload.sub)
    try:
        db.add(user_task)
        await db.commit()
        await db.refresh(user_task)
    except IntegrityError as e:
        await db.rollback()
        error_msg = str(e.orig).lower()

        if 'task' in error_msg:
            raise HTTPException(status_code=400, detail='Таска вже існує')

        raise HTTPException(
            status_code=400,
            detail="Помилка валідації даних бази даних"
        )


    return user_task

@router.put("/task", response_model=TaskOut)
async def edit_task_for_me(eid: int, up_task: TaskUpdate, payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == eid, Task.user_id == payload.sub))
    user_tasks = result.scalars().first()
    
    if not user_tasks:
        raise HTTPException(status_code=404, detail='Task not found')
    
    user_tasks.title = up_task.title if up_task.title is not None else user_tasks.title
    user_tasks.description = up_task.description if up_task.description is not None else user_tasks.description
    user_tasks.category = up_task.category if up_task.category is not None else user_tasks.category
    user_tasks.status = up_task.status if up_task.status is not None else user_tasks.status

    await db.commit()
    await db.refresh(user_tasks)
    return user_tasks