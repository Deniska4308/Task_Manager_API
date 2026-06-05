from typing import Optional
from datetime import datetime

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