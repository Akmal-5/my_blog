from pydantic import BaseModel


class LoginRequest (BaseModel) :
    nickname :  str
    password : str


class TokenResponse (BaseModel): 
    token : str