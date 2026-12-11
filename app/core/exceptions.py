class AppError (Exception) :
    pass

class NotFoundError (AppError) :
    pass

class ConflictError (AppError):
    pass

class AuthError (AppError) :
    pass

class ValidationAppError (AppError):
    pass

class UserNotFoundError (NotFoundError) :
    pass

class EmailAlreadyExistsError (ConflictError) :
    pass

class NicknameAlreadyExistsError (ConflictError):
    pass

class UserAlreadyExistsError (ConflictError) :
    pass


class InvalidCredentialsError(AuthError):
    pass

class InvalidTokenError(AuthError):
    pass

class PostNotFoundError (NotFoundError) :
    pass


class CommentNotGoundError (NotFoundError):
    pass

#Не верный формат
class InvalidImageError (ValidationAppError):
    pass

#Слишком бальшой файл
class ImageTooLargeError (ValidationAppError):
    pass