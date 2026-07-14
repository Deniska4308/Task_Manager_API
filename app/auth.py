from pydantic import BaseModel
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.security import authx

hashpass = PasswordHash([Argon2Hasher()])

def hash_password(password: str) -> str:
    return hashpass.hash(password)

def verify_password(password_raw: str, password_hash: str) -> bool:
    return hashpass.verify(password_raw, password_hash)


class UserLogin(BaseModel):
    username: str
    password: str

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, Response
from app.models import User
from app.schemas import UserPost, UserOut
from app.database import AsyncSession, get_db
from app.utils.utils import random_avatar

router = APIRouter(
    prefix='/api',
    tags=['Auth', 'User']
)

@router.post("/register", response_model=UserOut)
async def register(new_user: UserPost, db: AsyncSession = Depends(get_db)):
    db_user = User(username=new_user.username, email=new_user.email, password_hash=hash_password(new_user.password), user_avatar=random_avatar(), role='user')

    try:
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
    except IntegrityError as e:
        await db.rollback()
        error_msg = str(e.orig).lower()

        if 'email' in error_msg:
            raise HTTPException(
                status_code=400,
                detail='Користувач з таким email вже існує'
            )
        if 'username' in error_msg:
            raise HTTPException(
                status_code=400,
                detail='Користувач з таким username вже існує'
            )

        raise HTTPException(
            status_code=400,
            detail="Помилка валідації даних бази даних"
        )



    return db_user

@router.post("/login")
async def login(user_input: UserLogin, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == user_input.username))
    db_user = result.scalars().first()

    if not db_user:
        raise HTTPException(status_code=404, detail='User not found')

    if not verify_password(user_input.password, db_user.password_hash):
        raise HTTPException(status_code=401, detail='Incorrect password')

    access_token = authx.create_access_token(
        uid=str(db_user.id)
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False, # Use False for localhost because HTTPS is not available
        samesite="lax",
        path="/",
        max_age=3600
    )

    return {"access_token": access_token, "token_type": "bearer"}