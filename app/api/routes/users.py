from typing import Annotated
from app.api.dependencies import get_user_service
from app.schemas.users import UserCreate , UserRead , UserUpdate
from app.service.users import UserService
from fastapi import APIRouter , Depends , status

router = APIRouter(prefix="/users" , tags=["Users"])

@router.post("/create" , response_model=UserRead , status_code=status.HTTP_201_CREATED)
async def create_user (user_service : Annotated [UserService , Depends(get_user_service)] ,
                       user : UserCreate
                       ) :

        return await user_service.service_create_user(user)
        
@router.get("/{user_id}" , response_model=UserRead)
async def get_user (user_service : Annotated [UserService , Depends(get_user_service)] ,
                    user_id : int
                    ) :
        return await user_service.service_get_user(user_id)
        
@router.delete("/{user_id}" ,  status_code=status.HTTP_204_NO_CONTENT)
async def delete_user (user_service : Annotated [UserService , Depends(get_user_service)],
                       user_id : int
                       ) :
    
        await user_service.service_delete_user(user_id)
        
@router.patch("/{user_id}" , response_model=UserRead)
async def update_user (user_service : Annotated [UserService , Depends(get_user_service)] ,
                       user_id : int,
                       newdata : UserUpdate 
                       ) :
    
        return await user_service.service_update_user(user_id , newdata)