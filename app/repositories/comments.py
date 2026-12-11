from app.models.post import Post
from app.models.comment import Comment
from sqlalchemy import select , func
from sqlalchemy.orm import joinedload 
from sqlalchemy.ext.asyncio import AsyncSession 



class CommentRepository :
    def __init__(self , session : AsyncSession):
        self.session = session
        
        
    async def repo_create_comment (self ,user_id : int , post_id : int , text : str) :
        
        new_comment = Comment(
            
            text = text,
            user_id = user_id ,
            post_id = post_id
            
        )
        
        self.session.add(new_comment)
        await self.session.flush()
        return new_comment
    
    async def repo_get_posts (self, post_id : int ,  limit : int , offset : int) :
        
        stmt = (
            
            select(Comment)
            .options(joinedload(Comment.user))
            .order_by(Comment.id)
            .limit(limit)
            .offset(offset)
            
        ).where(Comment.post_id == post_id)
        
        
        result = await self.session.scalars(stmt)
        return result.all()
    
    async def get_count_comment (self , post_id):
        
        stmt = select(func.count()).select_from(Comment).where(Comment.post_id == post_id)
        return await self.session.scalar(stmt)
    
    async def repo_get_comment_user(self , comment_id : int, user_id : int , post_id : int):
        stmt = select(Comment).where(Comment.id == comment_id , Comment.post_id == post_id , Comment.user_id == user_id)
        return await self.session.scalar(stmt)
    
    async def repo_update_comment(self  ,comment : Comment,text : str):
        comment.text = text
        
        await self.session.flush()
        return comment
    
    async def repo_delete_comment (self , comment:Comment):
        await self.session.delete(comment)