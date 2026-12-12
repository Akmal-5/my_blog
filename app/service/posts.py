import math
from app.storage.image import MAX_IMAGE_SIZE , save_image , delete_image
from app.core.exceptions import PostNotFoundError , InvalidImageError , ImageTooLargeError
from app.schemas.posts import  PostCreate , PostUpdate , PostPage
from app.schemas.pagination import PaginationParams
#Это просто ради теста пока что
from app.repositories.posts import PostRepositories
from sqlalchemy.ext.asyncio import AsyncSession

class PostService :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        self.repo = PostRepositories(self.session)
    
    async def service_get_posts (self , page_and_size :PaginationParams ):
        
        offset = page_and_size.offset
        
        get_post =  await self.repo.repo_get_posts(page_and_size.size , offset)
        count_post = await self.repo.repo_get_countpost()
        pages = math.ceil(count_post / page_and_size.size)
        
        return PostPage(
            items=get_post,
            total=count_post,
            page=page_and_size.page,
            size=page_and_size.size,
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
            
        image_name = post.image_path
                    
        await self.repo.repo_delete_post(post)
        await self.session.commit()
        delete_image(image_name)
        
    async def service_get_post (self, post_id : int) :
        
         post = await self.repo.repo_get_post_detail(post_id)
         
         if post is None :
             
                raise PostNotFoundError("Пост не найден")
            
         return post
     
    async def service_upload_image(self , user_id : int , post_id : int , data : bytes) :
        
        post = await self.repo.repo_get_post_by_id_and_user_id(post_id , user_id)
        if post is None:
            raise PostNotFoundError("Пост не найден")
        
        if len(data) > MAX_IMAGE_SIZE:
            raise ImageTooLargeError("Файл больше 5 мб")
        
        new_name = save_image(data)
        old_name = post.image_path
        
        try :
            await self.repo.repo_update_post(post , {"image_path": new_name})
            await self.session.commit()
        except Exception:
            delete_image(new_name)
            raise
        
        delete_image(old_name)
        return post