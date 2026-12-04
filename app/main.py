from app.api.routes.users import router as router_users
from app.api.exception_handlers import register_exception_handlers
from app.api.routes.posts import router as router_posts
from fastapi import FastAPI

app = FastAPI()

register_exception_handlers(app)

app.include_router(router_users)

app.include_router(router_posts)