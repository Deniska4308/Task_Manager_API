from app.database import init_db
from app.routers import user_routs, task_routs
from app import auth
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def main():
    return "Task Manager API"

@app.on_event("startup")
async def on_startup():
    await init_db()

app.include_router(user_routs.router)
app.include_router(task_routs.router)
app.include_router(auth.router)