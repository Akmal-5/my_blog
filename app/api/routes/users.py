from typing import Annotated
from app.api.dependencies import get_user_service
from app.core.exceptions import (EmailAlreadyExistsError ,
                                 NicknameAlreadyExistsError ,
                                 UserNotFoundError,
                                 UserAlreadyExistsError
                                 )
from app.schemas.users import UserCreate , UserRead , UserUpdate
from app.service.users import UserService
from fastapi import APIRouter , Depends , status , HTTPException

router = APIRouter(prefix="/users" , tags=["Users"])

@router.post("/create" , response_model=UserRead , status_code=status.HTTP_201_CREATED)
async def create_user (user_service : Annotated [UserService , Depends(get_user_service)] ,
                       user : UserCreate
                       ) :
    try :
        return await user_service.service_create_user(user)
    except (EmailAlreadyExistsError , NicknameAlreadyExistsError , UserAlreadyExistsError) as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT ,
                            detail= str(e)
                            )
        
@router.get("/{user_id}" , response_model=UserRead)
async def get_user (user_service : Annotated [UserService , Depends(get_user_service)] ,
                    user_id : int
                    ) :
    try :
        return await user_service.service_get_user(user_id)
    except UserNotFoundError as e :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=str(e)
                            )
        
@router.delete("/{user_id}" ,  status_code=status.HTTP_204_NO_CONTENT)
async def delete_user (user_service : Annotated [UserService , Depends(get_user_service)],
                       user_id : int
                       ) :
    
    try :
        await user_service.service_delete_user(user_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=str(e)
                            )
        
@router.patch("/{user_id}" , response_model=UserRead)
async def update_user (user_service : Annotated [UserService , Depends(get_user_service)] ,
                       user_id : int,
                       newdata : UserUpdate 
                       ) :
    
    try :
        return await user_service.service_update_user(user_id , newdata)
    except (EmailAlreadyExistsError , NicknameAlreadyExistsError , UserAlreadyExistsError) as e:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT ,
                                detail= str(e)
                                )
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND ,
                            detail=str(e)
                            )
