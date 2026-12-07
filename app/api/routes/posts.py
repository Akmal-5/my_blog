from typing import Annotated
from app.service.posts import PostService
from app.schemas.posts import PostList , PostRead , PostCreate 
from app.api.dependencies import get_post_service , get_current_user_id
from fastapi import APIRouter , Depends , Query

router = APIRouter(prefix="/posts" , tags=["Posts"])

@router.get("" , response_model=list[PostList])
async def get_posts (post_service : Annotated[PostService , Depends(get_post_service)] ,
                     size : Annotated[int , Query(ge=1 , le=10)] = 1,
                     page : Annotated[int , Query(ge=1)] = 5
                     ) :
    
    return await post_service.service_get_post(size , page)

@router.post("" , response_model=PostRead)
async def create_post (post_service : Annotated[PostService , Depends(get_post_service)],
                       user_id : Annotated[int , Depends(get_current_user_id)],
                       post : PostCreate
                       ) :
    return await post_service.service_create_post(user_id , post)