from app.database import get_db, AsyncSession
from app.models import User, Task
from app.schemas import UserPost, UserUpdate, UserOut, TaskOut, UserListOut
from app.auth import hash_password
from app.security import authx, TokenPayload

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import select, func, Select

router = APIRouter(
    tags=["User"],
    prefix="/api"
)

#CRUD для юзера
@router.post("/user", response_model=UserOut, tags=["User"])
async def post_user(new_user: UserPost, db: AsyncSession = Depends(get_db)):
    db_user = User(username=new_user.username, email=new_user.email, password_hash=hash_password(new_user.password))
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

@router.get("/users_list", response_model=UserListOut, tags=["User"])
async def get_all_users(skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    count = await db.scalar(
        select(func.count()).select_from(User)
    )
    result = await db.execute(select(User).offset(skip).limit(limit))
    db_users = result.scalars().all()
    return {
        "items": db_users,
        "userCount": count
    }

@router.get("/user", response_model=UserOut, tags=["User"])
async def get_user(uid: int, db: AsyncSession = Depends(get_db)):

    query = select(User)

    result = await db.execute(query.where(User.id == uid))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

@router.put("/user/{uid}", response_model=UserOut, tags=["User"])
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

@router.delete("/user/{uid}", response_model=UserOut, tags=["User"])
async def delete_user(uid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == uid))
    db_user = result.scalars().first()
    await db.delete(db_user)
    await db.commit()
    return db_user

@router.get("/me", response_model=UserOut)
async def get_me(payload: TokenPayload = Depends(authx.access_token_required), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == payload.sub))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return user

