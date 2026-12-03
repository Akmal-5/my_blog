from typing import Annotated
from app.core.exceptions import (EmailAlreadyExistsError ,
                                 NicknameAlreadyExistsError ,
                                 UserNotFoundError,
                                 UserAlreadyExistsError
                                 )
from app.db.session import get_session
from app.schemas.users import UserCreate , UserRead , UserUpdate
from app.service.users import UserService
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter , Depends , status , HTTPException

router = APIRouter(prefix="/users" , tags=["Users"])

@router.post("/create" , response_model=UserRead , status_code=status.HTTP_201_CREATED)
async def create_user (session : Annotated[AsyncSession , Depends(get_session)] ,
                       user : UserCreate
                       ) :
    
    result = UserService(session)
    
    try :
        return await result.service_create_user(user)
    except (EmailAlreadyExistsError , NicknameAlreadyExistsError , UserAlreadyExistsError) as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT ,
                            detail= str(e)
                            )
        
@router.get("/{user_id}" , response_model=UserRead)
async def get_user (session : Annotated[AsyncSession , Depends(get_session)] ,
                    user_id : int
                    ) :
    result = UserService(session)
    
    try :
        return await result.service_get_user(user_id)
    except UserNotFoundError :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Пользователь не найден"
                            )
        
        
@router.delete("/{user_id}" ,  status_code=status.HTTP_204_NO_CONTENT)
async def delete_user (session : Annotated[AsyncSession , Depends(get_session)] ,
                       user_id : int
                       ) :
    result = UserService(session)
    
    try :
        await result.service_delete_user(user_id)
        
    except UserNotFoundError :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Пользователь не найден"
                            )
        
@router.patch("/{user_id}" , response_model=UserRead)
async def update_user (session : Annotated[AsyncSession , Depends(get_session)] ,
                       user_id : int,
                       newdata : UserUpdate 
                       ) :
    result = UserService(session)
    
    try :
        return await result.service_update_user(user_id , newdata)
    
    except (EmailAlreadyExistsError , NicknameAlreadyExistsError , UserAlreadyExistsError) as e:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT ,
                                detail= str(e)
                                )
    except UserNotFoundError :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND ,
                            detail="Пользователь не найден"
                            ) 