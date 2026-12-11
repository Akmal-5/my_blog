import math
from app.schemas.comments import CreateComment , CommentScrol , UpdateComment
from app.schemas.pagination import PaginationParams
from app.core.exceptions import PostNotFoundError , CommentNotGoundError
from app.repositories.comments import CommentRepository
from app.repositories.posts import PostRepositories
from sqlalchemy.ext.asyncio import AsyncSession


class CommetService :
    
    def __init__(self , session : AsyncSession):
        self.session = session
        self.repo_comment  = CommentRepository(self.session)
        self.repo_post = PostRepositories(self.session)
        
    async def service_create_comment (self ,user_id : int , post_id : int ,  comment : CreateComment) :
        post = await self.repo_post.repo_get_post_by_id(post_id)
        
        if post is None :
            raise PostNotFoundError("Пост не найден")
        
        
        new_comment = await self.repo_comment.repo_create_comment(user_id  , post.id , comment.text)
        await self.session.commit()
        return new_comment
    
    async def service_get_comments (self ,post_id : int , page_and_size : PaginationParams) :
        post = await self.repo_post.repo_get_post_by_id(post_id)
        
        if post is None:
            raise PostNotFoundError("Пост не найден")
        
        offset = page_and_size.offset
        get_comment = await self.repo_comment.repo_get_posts( post_id,page_and_size.size , offset)
        count_comment = await self.repo_comment.get_count_comment(post_id)
        pages = math.ceil(count_comment / page_and_size.size)
        return CommentScrol(
            items=get_comment,
            total=count_comment,
            page=page_and_size.page,
            size=page_and_size.size,
            pages=pages
        )
        
        
    async def service_update_comment(self , user_id : int , post_id : int ,comment_id : int , newcomment : UpdateComment) :
        
        post = await self.repo_post.repo_get_post_by_id(post_id)        
        
        if post is None:
                raise PostNotFoundError("Пост не найден")
        
        comment = await self.repo_comment.repo_get_comment_user(comment_id, user_id , post_id)
        
        if comment is None :
            raise CommentNotGoundError("Комментария не найдена !")
        
        update_data = newcomment.model_dump(exclude_unset=True ,exclude_none=True)
        
        if not update_data :
            return comment
        
        update_comment = await self.repo_comment.repo_update_comment(comment , newcomment.text)
        await self.session.commit()
        return update_comment
    
    
    async def service_delete_comment (self , user_id : int , post_id : int,comment_id :int):
        post = await self.repo_post.repo_get_post_by_id(post_id)        
                
        if post is None:
            raise PostNotFoundError("Пост не найден")
                
        comment = await self.repo_comment.repo_get_comment_user(comment_id, user_id , post_id)
                
        if comment is None :
            raise CommentNotGoundError("Комментария не найдена !")
        
        await self.repo_comment.repo_delete_comment(comment)
        await self.session.commit()