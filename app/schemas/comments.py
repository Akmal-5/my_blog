from app.schemas.users import UserPublic 
from pydantic import BaseModel , ConfigDict

class CreateComment (BaseModel) :
    
    text : str
       
class ResponseComment (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    text : str
    user_id : int

class UpdateComment(BaseModel):

    text : str | None = None

class CommentRead (BaseModel):
    
    model_config = ConfigDict(from_attributes=True)
    
    id  : int
    text : str
    user : UserPublic
    
class CommentScrol (BaseModel):
    
    itmes : list[CommentRead]
    total : int
    page : int
    size : int
    pages : int