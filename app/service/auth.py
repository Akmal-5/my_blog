from app.repositories.users import UserRepository
from app.core.security import create_access_token , create_refresh_token
from app.core.security import verify_password
from app.core.exceptions import InvalidCredentialsError , InvalidTokenError
from app.schemas.auth import LoginRequest , TokenResponse , AccessTokenResponse
from sqlalchemy.ext.asyncio import AsyncSession


class AuthService :
    def __init__(self , session : AsyncSession ):
        self.session = session
        self.repo = UserRepository(self.session)
        
    async def login (self , data :LoginRequest) :
        
        user = await self.repo.get_user_by_nickname(data.nickname)
        
        if user is None :
            raise InvalidCredentialsError("Неверный ник или пароль") 
        
        password_teste = verify_password(data.password , user.password)
        
        if not password_teste :
            raise InvalidCredentialsError("Неверный ник или пароль")
        
        access_token =  create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        
        return TokenResponse(access_token=access_token,
                             refresh_token=refresh_token
                             )
        
    async def refresh (self , user_id : int):
        user = await self.repo.get_user_by_id(user_id)
        if user is None :
                raise InvalidTokenError("токен недействителен")
                
        access_token = create_access_token(user_id)
        return AccessTokenResponse(access_token=access_token)