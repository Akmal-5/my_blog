from app.schemas.posts import  PostCreate
from app.repositories.posts import PostRepositories
from sqlalchemy.ext.asyncio import AsyncSession

class PostService :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        self.repo = PostRepositories(self.session)
    
    async def service_get_post (self , size : int , page : int):
        
        offset = (page - 1) * size
        
        return await self.repo.repo_get_posts(size , offset)
    
    
    async def service_create_post (self , user_id : int ,  post : PostCreate) :
        
        result =  await self.repo.repo_create_post(user_id , post)
        await self.session.commit()
        return result