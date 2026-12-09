import math
from app.core.exceptions import PostNotFoundError
from app.schemas.posts import  PostCreate , PostUpdate , PostPage
from app.repositories.posts import PostRepositories
from sqlalchemy.ext.asyncio import AsyncSession


class PostService :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        self.repo = PostRepositories(self.session)
    
    async def service_get_posts (self , size : int , page : int):
        
        offset = (page - 1) * size
        
        get_post =  await self.repo.repo_get_posts(size , offset)
        count_post = await self.repo.repo_get_countpost()
        pages = math.ceil(count_post / size)
        
        return PostPage(
            items=get_post,
            total=count_post,
            page=page,
            size=size,
            pages=pages
        )        
    
    async def service_create_post (self , user_id : int ,  post : PostCreate) :
        
        result =  await self.repo.repo_create_post(user_id , post)
        await self.session.commit()
        return result
    
    async def service_update_post (self , user_id : int , post_id : int ,  newdata : PostUpdate ):
    
        get_post = await self.repo.repo_get_post_by_id_and_user_id(post_id , user_id)
        
        if get_post is None :
            raise PostNotFoundError("Пост не найден")
        
        update_data =  newdata.model_dump(exclude_unset=True , exclude_none=True)
        
        if not update_data: 
            return get_post
        
        update_post_data = await self.repo.repo_update_post(get_post , update_data)
        await self.session.commit()
        return update_post_data
    
    
    async def service_delete_post (self , user_id : int , post_id : int) :
        
        post = await self.repo.repo_get_post_by_id_and_user_id(post_id , user_id)
        
        if post is None :
                raise PostNotFoundError("Пост не найден")
        
        await self.repo.repo_delete_post(post)
        await self.session.commit()
        
        
    async def service_get_post (self , user_id , post_id : int) :
        
         post = await self.repo.repo_get_post_by_id_and_user_id(post_id , user_id)
         
         if post is None :
                raise PostNotFoundError("Пост не найден")
            
         return post