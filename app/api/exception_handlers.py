from app.core.exceptions import NotFoundError , ConflictError , AuthError , ValidationAppError
from fastapi import FastAPI , Request ,  status
from fastapi.responses import JSONResponse

def register_exception_handlers(app : FastAPI) :
    
    @app.exception_handler(NotFoundError)
    async def  not_found_handler (request : Request , exc : NotFoundError) :
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail" : str(exc)}
        )
        
    @app.exception_handler(ConflictError)
    async def conflict_handler (request : Request , exc : ConflictError) :
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail" : str(exc)}
        )
        
    @app.exception_handler(AuthError)
    async def autherror_handler (request : Request , exc : AuthError) :
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail" : str(exc)}
        )
        
    @app.exception_handler(ValidationAppError)
    async def validation_error (request : Request , exc: ValidationAppError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail" : str(exc)}
        )