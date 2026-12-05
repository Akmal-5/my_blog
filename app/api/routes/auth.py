from typing import Annotated
from app.service.auth import AuthService
from app.schemas.auth import LoginRequest , TokenResponse
from app.api.dependencies import get_auth_service
from app.service.auth import AuthService
from fastapi import APIRouter , Depends


router = APIRouter(prefix="/auth" , tags=["Auth"])


@router.post("/login" , response_model= TokenResponse)
async def user_login (auth_service : Annotated[AuthService , Depends(get_auth_service)] ,
                      login_req : LoginRequest
                      ) :
    
    return await auth_service.login(login_req)