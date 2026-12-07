from app.schemas.users import UserPublic
from pydantic import BaseModel , Field , ConfigDict


class PostCreate (BaseModel):

    title : str
    content : str
    user_id : int


class PostRead (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    title : str
    content : str
    user_id : int

    
class PostList (BaseModel): 
    posts : list[PostRead]