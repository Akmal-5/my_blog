from app.core.exceptions import EmailAlreadyExistsError , NicknameAlreadyExistsError , UserNotFoundError
from app.repositories.users import UserRepository
from app.schemas.users import UserCreate
from sqlalchemy.ext.asyncio import AsyncSession 

class UserService :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        
    async def service_create_user (self , user : UserCreate) :
        
        user_get = UserRepository(self.session)
        
        get_user_nickname = await user_get.get_uesr_by_nickname(user.nickname)
        
        if get_user_nickname is not None :
            raise NicknameAlreadyExistsError("Пользователь с таким ником уже существует")
        
        get_user_email = await user_get.get_user_by_email(user.email)
        
        if get_user_email  is not None :
            raise EmailAlreadyExistsError ("Пользователь с такой почтой уже существует")
        
        result =  await user_get.create_user(user)
        
        await self.session.commit()
        await self.session.refresh(result)
        return result
    
    
    async def service_get_user (self, user_id : int) :
        
        user = UserRepository(self.session)
        
        get_user_id = await user.get_user_by_id(user_id)
        
        if get_user_id is None :
            
            raise UserNotFoundError("Пользователь не найден !")
        
        return get_user_id
    
    async def service_delete_user (self , user_id : int) :
    
        user = UserRepository(self.session)
        
        get_user = await user.get_user_by_id(user_id)
        
        if get_user is None :
            raise UserNotFoundError("Пользователь не найден")
        
        await user.repository_delete_user(get_user)
        await self.session.commit()