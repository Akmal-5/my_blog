from app.schemas.users import UserPublic
from pydantic import BaseModel , Field , ConfigDict

class PostCreate (BaseModel):
    
    title : str = Field(min_length=7 , max_length=70)
    content : str = Field(min_length=1)


class PostUpdate (BaseModel) :
    
    title : str|None = Field(default=None ,min_length=7 , max_length=70)
    content : str | None = Field(default=None , min_length=1)

class PostShort(BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    title : str
    content : str = Field(min_length=1)
    user_id : int
    image_path : str | None = None

class PostRead (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True) 
    
    id : int
    title : str
    image_path : str | None = None
    user : UserPublic

 
class PostPage (BaseModel):
    
    items : list[PostRead]
    total : int
    page : int
    size : int
    pages : int
    
    
class PostReadOnly(PostRead) :
    content : str