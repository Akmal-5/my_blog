from typing import Annotated
from app.service.posts import PostService
from app.schemas.posts import PostList , PostShort , PostCreate , PostUpdate
from app.api.dependencies import get_post_service , get_current_user_id
from fastapi import APIRouter , Depends , Query , status

router = APIRouter(prefix="/posts" , tags=["Posts"])

@router.get("" , response_model=list[PostList])
async def get_posts (post_service : Annotated[PostService , Depends(get_post_service)] ,
                     size : Annotated[int , Query(ge=1 , le=10)] = 1,
                     page : Annotated[int , Query(ge=1)] = 5
                     ) :
    
    return await post_service.service_get_posts(size , page)

@router.post("" , response_model=PostShort)
async def create_post (post_service : Annotated[PostService , Depends(get_post_service)],
                       user_id : Annotated[int , Depends(get_current_user_id)],
                       post : PostCreate
                       ) :
    return await post_service.service_create_post(user_id , post)

@router.get("{post_id}" , response_model=PostShort)
async def get_post(post_service : Annotated[PostService , Depends(get_post_service)] ,
                   user_id : Annotated[int , Depends(get_current_user_id)],
                   post_id : int
                   ) :
    return await post_service.service_get_post(user_id , post_id)


@router.patch("/{post_id}" , response_model=PostShort)
async def update_post (post_service : Annotated[PostService , Depends(get_post_service)] ,
                       user_id : Annotated[int , Depends(get_current_user_id)],
                       post_id : int,
                       newdata : PostUpdate
                       ) :
    return await post_service.service_update_post(user_id , post_id , newdata)

@router.delete("/{post_id}" , status_code= status.HTTP_204_NO_CONTENT)
async def delete_post (post_service : Annotated[PostService , Depends(get_post_service)],
                       user_id : Annotated[int , Depends(get_current_user_id)],
                       post_id : int
                       ) :
    
    await post_service.service_delete_post(user_id , post_id)