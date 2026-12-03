from pydantic import BaseModel , EmailStr , ConfigDict , Field

class UserCreate (BaseModel) :
    nickname : str = Field(max_length=90)
    email : EmailStr = Field(max_length=100)
    password : str = Field(max_length=100)
    
class UserRead (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    nickname : str
    email : EmailStr

class UserUpdate (BaseModel) :
    
    nickname : str | None = None
    email : EmailStr | None = None