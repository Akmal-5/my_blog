from typing import Annotated
from app.service.posts import PostService
from app.storage.image import MAX_IMAGE_SIZE
from app.schemas.posts import (PostShort , 
                               PostCreate ,
                               PostUpdate ,
                               PostPage ,
                               PostRead ,
                               PostReadOnly
                               )
from app.schemas.pagination import PaginationParams
from app.api.dependencies import get_post_service , get_current_user_id
from fastapi import APIRouter , Depends , Query , status , UploadFile , File

router = APIRouter(prefix="/posts" , tags=["Posts"])

@router.get("" , response_model=PostPage)
async def get_posts (post_service : Annotated[PostService , Depends(get_post_service)] ,
                     page_size : Annotated[PaginationParams , Query()]
                     ) :
    
    return await post_service.service_get_posts(page_size)

@router.post("" , response_model=PostShort , status_code=status.HTTP_201_CREATED)
async def create_post (post_service : Annotated[PostService , Depends(get_post_service)],
                       user_id : Annotated[int , Depends(get_current_user_id)],
                       post : PostCreate
                       ) :
    return await post_service.service_create_post(user_id , post)

@router.get("/{post_id}" , response_model=PostReadOnly)
async def get_post(post_service : Annotated[PostService , Depends(get_post_service)] ,
                   post_id : int
                   ) :
    return await post_service.service_get_post(post_id)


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
    
    
@router.post("/{post_id}/image" , response_model=PostShort)
async def image_post(post_service : Annotated[PostService , Depends(get_post_service)] ,
                     user_id : Annotated[int , Depends(get_current_user_id)],
                     post_id : int,
                     file : Annotated[UploadFile , File()]              
                     ):
    
    data = await file.read(MAX_IMAGE_SIZE + 1)
    return await post_service.service_upload_image(user_id , post_id , data)