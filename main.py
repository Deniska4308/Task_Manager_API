from app.database import init_db
from app.routers import user_routs, task_routs, user_task_routs
from app import auth
from app.security import authx
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/avatar/defaults", StaticFiles(directory="./app/data/user_avatars_defaults"), name="avatar")

authx.handle_errors(app)

@app.get("/")
async def main():
    return "Task Manager API"

@app.on_event("startup")
async def on_startup():
    await init_db()


app.include_router(user_task_routs.router)
app.include_router(auth.router)
app.include_router(user_routs.router)
app.include_router(task_routs.router)