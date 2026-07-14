from typing import Optional, List
from datetime import datetime

#Pydantic схеми
from pydantic import BaseModel, Field, EmailStr

class UserOut(BaseModel):
    id: int
    username: str
    role: Optional[str]
    email: Optional[str]
    created_at: datetime
    user_avatar: Optional[str]

class UserListOut(BaseModel):
    items: List[UserOut]
    userCount: Optional[int] = 0

class UserPost(BaseModel):
    username: str = Field(..., min_length=4)
    email: Optional[str] = None
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    username: Optional[str] = None
    role: Optional[str]
    email: Optional[str] = None
    password_hash: Optional[str] = None
    user_avatar: Optional[str] = None

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: Optional[str] = None
    status: bool
    user_id: int
    created_at: datetime

class TaskPostUser(BaseModel):
    title: str
    description: Optional[str]
    category: Optional[str] = None

class TaskPost(TaskPostUser):
    user_id: int

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[bool] = None