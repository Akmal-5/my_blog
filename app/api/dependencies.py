from typing import Annotated
from app.db.session import get_session
from app.core.security import SECRET_KEY , ALGORITHM
from app.service.users import UserService
from app.service.posts import PostService
from app.service.auth import AuthService
from app.service.comments import CommetService
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
import jwt
from fastapi import Depends ,  HTTPException , status
from fastapi.security import HTTPAuthorizationCredentials , HTTPBearer

security = HTTPBearer()

def get_user_service (
    session : Annotated[AsyncSession ,Depends(get_session)]
    ) -> UserService :
    
    return UserService(session)

def get_auth_service (
    session : Annotated[AsyncSession , Depends(get_session)]
) -> AuthService:
    return AuthService(session)

def get_post_service(
    session : Annotated[AsyncSession , Depends(get_session)]
) -> PostService:
    return PostService(session)

def get_comment_service (
    session : Annotated[AsyncSession , Depends(get_session)]
) -> CommetService:
    return CommetService(session)

def decode_token (token : str , expected_type : str):
    try:
        payload = jwt.decode(token ,  SECRET_KEY, algorithms=[ALGORITHM])
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Token expired"
                            )
    except jwt.InvalidTokenError :
             raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                 detail="Invalid token"
                                 )
             
           
    if payload.get("type") != expected_type :
             raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                 detail = "Invalid token"
                                         )
             
    return int(payload["sub"])   
    


def get_current_user_id(credentials : Annotated[HTTPAuthorizationCredentials , Depends(security)]) :
    return decode_token(credentials.credentials , "access")


def get_refresh_user_id (credentials : Annotated[HTTPAuthorizationCredentials , Depends(security)]) :
    return decode_token(credentials.credentials , "refresh")