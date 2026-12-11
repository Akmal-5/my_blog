from pydantic import BaseModel , EmailStr , ConfigDict , Field

class UserCreate (BaseModel) :
    nickname : str = Field(min_length=3, max_length=90)
    email : EmailStr = Field(max_length=255)
    password : str = Field(min_length=8 , max_length=255)

class UserPublic (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    nickname : str
    
class UserRead (UserPublic) :
    
    email : EmailStr

class UserUpdate (BaseModel) :
    
    nickname : str | None = Field(default=None , max_length=90)
    email : EmailStr | None  = Field(default=None , max_length=90)