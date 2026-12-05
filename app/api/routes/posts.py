from typing import Annotated
from fastapi import APIRouter , Depends , HTTPException

router = APIRouter(prefix="/posts" , tags=["Posts"])

