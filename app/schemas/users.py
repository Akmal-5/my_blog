from pydantic import BaseModel , EmailStr , ConfigDict

class UserCreate (BaseModel) :
    nickname : str
    email : EmailStr
    password : str
    
class UserRead (BaseModel) :
    
    model_config = ConfigDict(from_attributes=True)
    
    id : int
    nickname : str
    email : EmailStr