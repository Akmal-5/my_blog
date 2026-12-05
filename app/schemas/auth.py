from pydantic import BaseModel


class LoginRequest (BaseModel) :
    nickname :  str
    password : str


class TokenResponse (BaseModel): 
    access_token : str
    refresh_token : str
    
    
class AccessTokenResponse (BaseModel) :
    access_token : str