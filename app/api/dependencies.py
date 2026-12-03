from typing import Annotated
from app.db.session import get_session
from app.service.users import UserService
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

def get_user_service (
    session : Annotated[AsyncSession ,Depends(get_session)]
    ) -> UserService :
    
    return UserService(session)