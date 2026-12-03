class AppError (Exception) :
    pass

class UserConflictError (AppError): 
    pass

class UserNotFoundError (AppError) :
    pass

class EmailAlreadyExistsError (UserConflictError) :
    pass

class NicknameAlreadyExistsError (UserConflictError):
    pass

class UserAlreadyExistsError (UserConflictError) :
    pass