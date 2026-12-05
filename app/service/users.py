from app.models.user import User
from app.core.security import  hash_password , verify_password
from app.core.exceptions import (EmailAlreadyExistsError ,
                                 NicknameAlreadyExistsError ,
                                 UserNotFoundError,
                                 UserAlreadyExistsError
                                 )
from app.repositories.users import UserRepository
from app.schemas.users import UserCreate , UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession 
from sqlalchemy.exc import IntegrityError

class UserService :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        self.repo = UserRepository(self.session)
        
    async def service_create_user (self , user : UserCreate) :
        get_user_nickname = await self.repo.get_user_by_nickname(user.nickname)
        
        if get_user_nickname is not None :
            raise NicknameAlreadyExistsError("Пользователь с таким ником уже существует.")
        
        get_user_email = await self.repo.get_user_by_email(user.email)
        
        if get_user_email  is not None :
            raise EmailAlreadyExistsError ("Пользователь с такой почтой уже существует.")
        
        hashed_password = hash_password(user.password)
        
        try :            
            result =  await self.repo.create_user(user , hashed_password)
            await self.session.commit()
            
        except IntegrityError :
            raise UserAlreadyExistsError("Пользователь с такими данными уже существует")
        return result
    
    
    async def service_get_user (self, user_id : int) :
        get_user_id = await self.repo.get_user_by_id(user_id)
        
        if get_user_id is None :
            
            raise UserNotFoundError("Пользователь не найден")
        
        return get_user_id
    
    async def service_delete_user (self , user_id : int) :        
        get_user = await self.repo.get_user_by_id(user_id)
        
        if get_user is None :
            raise UserNotFoundError("Пользователь не найден")
        
        await self.repo.repository_delete_user(get_user)
        await self.session.commit()
    
    async def _check_nickname_free (self, user : User , update_data : dict ) :
        user_get_nickname = update_data.get("nickname")
        
        if user_get_nickname is not None and  user_get_nickname != user.nickname :
            get_nickname = await self.repo.get_user_by_nickname(user_get_nickname)
            if get_nickname is not None :
                raise NicknameAlreadyExistsError("Пользователь с таким ником уже существуею.")
    
    async def _check_email_free (self , user : User , update_data : dict) :
        user_get_email = update_data.get("email")
        
        if user_get_email is not None and user_get_email != user.email :
            get_email = await self.repo.get_user_by_email(user_get_email)
            if get_email is not None :
                raise EmailAlreadyExistsError("Пользователь с такой почтой уже существует.")
    
    async def service_update_user (self , user_id : int ,  newdata: UserUpdate) :
        get_user = await self.repo.get_user_by_id(user_id)
        
        if get_user is None :
            raise UserNotFoundError("Пользователь не найден")
        
        update_data = newdata.model_dump(exclude_unset=True , exclude_none=True)
         
        if not update_data :
            return get_user
        
        await self._check_nickname_free(get_user , update_data)
        await self._check_email_free(get_user , update_data)
        
        try :
        
            update_user_data = await self.repo.update_user(get_user , update_data)
            await self.session.commit()        
        except IntegrityError :
            raise UserAlreadyExistsError("Пользователь с такими данными уже существует")

        return update_user_data