from typing import Annotated
from app.schemas.pagination import PaginationParams
from app.service.comments import CommetService
from app.api.dependencies import get_comment_service , get_current_user_id
from app.schemas.comments import CreateComment , ResponseComment , CommentScrol
from fastapi import APIRouter , Depends , Query

router = APIRouter(prefix="/comment" , tags=["Comment"])

@router.get("/{post_id}" , response_model=CommentScrol)
async def get_comments (comment_service : Annotated[CommetService , Depends(get_comment_service)],
                        page_size : Annotated[PaginationParams , Query()],
                        post_id : int
                        ) :
    return await comment_service.service_get_comments(post_id , page_size)


@router.post("/{post_id}" , response_model=ResponseComment)
async def create_comment (comment_service : Annotated[CommetService , Depends(get_comment_service)],
                          comment : CreateComment,
                          user_id : Annotated[int , Depends(get_current_user_id)],
                          post_id : int
                          ):
    
    return await comment_service.service_create_comment(user_id , post_id , comment)