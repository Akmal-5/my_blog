from app.core.config import settings
from app.api.routes.users import router as router_users
from app.api.routes.posts import router as router_posts
from app.api.routes.auth import router as reouter_auth
from app.api.routes.comments import router  as router_comments
from app.api.exception_handlers import register_exception_handlers
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()

register_exception_handlers(app)

app.include_router(router_users)

app.include_router(reouter_auth)

app.include_router(router_posts)

app.include_router(router_comments)

settings.upload_file.mkdir(parents= True,exist_ok=True)

app.mount("/uploads" , StaticFiles(directory = settings.upload_file) , name="uploads")