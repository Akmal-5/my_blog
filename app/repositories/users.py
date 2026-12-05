from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.users import UserCreate
from app.models.user import User
from sqlalchemy import select


class UserRepository :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        
    async def get_user_by_email (self, email  : str):
        
        stmt = select(User).where(
            User.email == email
        )
        
        return await self.session.scalar(stmt)
    
    async def get_user_by_nickname (self , nickname : str) :
        
        stmt = select(User).where(
            User.nickname == nickname
        )
        
        return await self.session.scalar(stmt)    
    
    async def get_user_by_id (self , user_id : int) :
        return await self.session.get(User , user_id)
    
    
    async def create_user (self , user : UserCreate , hashed_password : str) :
        create = User(
            nickname = user.nickname,
            email = user.email,
            password = hashed_password
            
        )
        self.session.add(create)
        await self.session.flush()
        return create
    
    async def update_user (self , user : User , update_data : dict ):
        
        for field , value in update_data.items():   
            setattr(user , field , value)
            
        await self.session.flush()
        return user  

    async def repository_delete_user (self, user : User) :
        
        await self.session.delete(user)