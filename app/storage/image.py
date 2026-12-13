import io
import uuid
from PIL import Image, UnidentifiedImageError
from app.core.config import settings
from app.core.exceptions import InvalidImageError

MAX_IMAGE_SIZE = 5*1024*1024

ALLOWED_FORMATS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}



def validate_image (data : bytes) :
    try :
        img = Image.open(io.BytesIO(data))
        image_format = img.format
        img.verify()
    
    except (UnidentifiedImageError, OSError , SyntaxError , Image.DecompressionBombError):
        raise InvalidImageError("Файл не является картинкой")
    
    
    if image_format not in ALLOWED_FORMATS :
        raise InvalidImageError("Разрешены только jpeg , png и webp")
    
    return ALLOWED_FORMATS[image_format]

def save_image (data : bytes) :
    ext = validate_image(data)
    filename = f"{uuid.uuid4().hex}{ext}"
    
    (settings.upload_file/filename).write_bytes(data)
    return filename

def delete_image (filename : str | None):
    if filename is None:
        
        return 
    
    (settings.upload_file / filename).unlink(missing_ok=True)