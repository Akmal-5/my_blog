from app.schemas.users import UserPublic
from pydantic import BaseModel , Field , ConfigDict


class PostCreate (BaseModel):

    title : str = Field(max_length=70)
    content : str
    user_id : int

class PostCreated(PostCreate) :
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    title : str
    content : str
    user_id : int
    
    
class PostRead (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    title : str
    content : str
    user_id : int
    user : UserPublic

    
class PostList (BaseModel): 
    posts : list[PostRead]
    
    
class PostUpdate (BaseModel) :
    title : str | None = None
    content : str | None = None