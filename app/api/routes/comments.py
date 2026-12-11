from typing import Annotated
from app.schemas.pagination import PaginationParams
from app.service.comments import CommetService
from app.api.dependencies import get_comment_service , get_current_user_id
from app.schemas.comments import CreateComment , ResponseComment , CommentScrol , UpdateComment
from fastapi import APIRouter , Depends , Query , status

router = APIRouter(prefix="/comment" , tags=["Comment"])

@router.get("/{post_id}" , response_model=CommentScrol)
async def get_comments (comment_service : Annotated[CommetService , Depends(get_comment_service)],
                        page_size : Annotated[PaginationParams , Query()],
                        post_id : int
                        ) :
    return await comment_service.service_get_comments(post_id , page_size)


@router.post("/{post_id}" , response_model=ResponseComment , status_code=status.HTTP_201_CREATED)
async def create_comment (comment_service : Annotated[CommetService , Depends(get_comment_service)],
                          comment : CreateComment,
                          user_id : Annotated[int , Depends(get_current_user_id)],
                          post_id : int
                          ):
    
    return await comment_service.service_create_comment(user_id , post_id , comment)

@router.patch("/{post_id}/{comment_id}" , response_model= ResponseComment)
async def update_comment(comment_service : Annotated[CommetService , Depends(get_comment_service)] ,
                      user_id : Annotated[int , Depends(get_current_user_id)],
                      post_id : int,
                      comment_id : int ,
                      newcomment : UpdateComment
                      ):
    return await comment_service.service_update_comment(user_id , post_id , comment_id , newcomment)

@router.delete("/{post_id}/{comment_id}" ,status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment (comment_service : Annotated[CommetService , Depends(get_comment_service)] ,
                          user_id : Annotated[int , Depends(get_current_user_id)] ,
                          post_id : int,
                          comment_id : int
                          ):
    await comment_service.service_delete_comment(user_id , post_id , comment_id)