from app.repositories.users import UserRepository
from app.core.security import create_access_token
from app.core.security import verify_password
from app.core.exceptions import InvalidCredentialsError
from app.schemas.auth import LoginRequest , TokenResponse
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
        
        token =  create_access_token(user.id)
        return TokenResponse(token=token)