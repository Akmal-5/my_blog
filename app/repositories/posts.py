from app.schemas.posts import  PostCreate
from app.models.post import Post
from sqlalchemy import select , func
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession


class PostRepositories : 
    def __init__(self , session : AsyncSession):
        self.session = session
        
        
    async def repo_get_posts (self , limit : int , offset : int) :
        stmt = (
                    select(Post)
                    .options(joinedload(Post.user))
                    .order_by(Post.id.desc())
                    .limit(limit)
                    .offset(offset)
                )
                
        result =  await self.session.scalars(stmt)
        return result.all()
    
    async def repo_get_post_by_id_and_user_id (self , post_id : int , user_id : int) :
            
            stmt = select(Post).where(Post.id == post_id, Post.user_id == user_id)
            return await self.session.scalar(stmt)
    
    async def repo_get_countpost (self):
        
        stmt = select(func.count()).select_from(Post)
        return await self.session.scalar(stmt)
        
    async def repo_get_post_detail (self , post_id : int) :
        
        stmt = select(Post).options(
            joinedload(Post.user)
        ).where(Post.id == post_id)
        
        return await self.session.scalar(stmt)
    
    async def repo_get_post_by_id (self , post_id : int) :
        return await  self.session.get(Post , post_id)
    
    
    async def repo_create_post (self ,user_id : int ,  post : PostCreate) :
        
        new_post = Post(
            title = post.title,
            content = post.content,
            user_id = user_id
        )
        
        self.session.add(new_post)
        await self.session.flush()
        return new_post
    
    async def repo_update_post (self , post: Post , update_data : dict) :
        
        for field , value in update_data.items() :
            
            setattr(post , field , value)
            
        await self.session.flush()
        return post
    
    
    async def repo_delete_post (self , post : Post) :
        
        await self.session.delete(post)