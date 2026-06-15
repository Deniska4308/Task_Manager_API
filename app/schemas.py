from typing import Optional
from datetime import datetime

#Pydantic схеми
from pydantic import BaseModel

class UserOut(BaseModel):
    id: int
    username: str
    role: Optional[str] = "user"
    email: Optional[str]
    created_at: datetime

class UserPost(BaseModel):
    username: str
    role: Optional[str] = "user"
    email: Optional[str]
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = "user"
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