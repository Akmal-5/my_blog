from app.api.routes.users import router as users_routers
from fastapi import FastAPI

app = FastAPI()

app.include_router(users_routers)