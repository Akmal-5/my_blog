from app.core.config import settings
from datetime import datetime , timedelta , timezone
import jwt
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

SECRET_KEY = settings.secret_key
ALGORITHM = "HS256"

ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"

ACCESS_TOKEN_MINUTES= 30
REFRESH_TOKEN_WEEKS = 2

def hash_password (plain_password : str) :
    return password_hash.hash(plain_password)

def verify_password (plain_password : str , hashed_password : str) :
    return password_hash.verify(plain_password , hashed_password)


def _create_token(user_id : int , token_type : str , expires_delta : timedelta) :
    now = datetime.now(timezone.utc)
    
    payload = {
        "sub" : str(user_id),
        "type" : token_type,
        "iat" : now,
        "exp" : now + expires_delta
    }
    
    return jwt.encode(payload , SECRET_KEY , algorithm=ALGORITHM)


def create_access_token (user_id : int): 
    return _create_token(user_id , ACCESS_TOKEN_TYPE , timedelta(minutes=ACCESS_TOKEN_MINUTES))

def create_refresh_token (user_id : int): 
    return _create_token(user_id , REFRESH_TOKEN_TYPE , timedelta(weeks=REFRESH_TOKEN_WEEKS))