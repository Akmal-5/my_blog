from typing import Annotated
from app.core.config import settings
from datetime import datetime , timedelta , timezone
import jwt
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

SECRET_KEY = settings.secret_key
ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES= 30

def hash_password (plain_password : str) :
    return password_hash.hash(plain_password)

def verify_password (plain_password : str , hashed_password : str) :
    return password_hash.verify(plain_password , hashed_password)


def create_access_token (user_id : int): 
    now = datetime.now(timezone.utc)
    
    payload = {
        "sub" : str(user_id),
        "iat" : now, #Когда выдан
        "exp" : now + timedelta(minutes=ACCESS_TOKEN_MINUTES) # Когда истекает
    }
    return jwt.encode(payload , SECRET_KEY , algorithm=ALGORITHM)
