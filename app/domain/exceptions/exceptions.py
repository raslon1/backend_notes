class DomainException(Exception):
    pass


class UserNotFoundException(DomainException):
    def __init__(self, user_id: int = None, email: str = None):
        if user_id:
            message = f"User with id {user_id} not found"
        elif email:
            message = f"User with email {email} not found"
        else:
            message = "User not found"
        super().__init__(message)


class UserAlreadyExistsException(DomainException):
    def __init__(self, email: str):
        super().__init__(f"User with email {email} already exists")


class NoteNotFoundException(DomainException):
    def __init__(self, note_id: int):
        super().__init__(f"Note with id {note_id} not found")


class UnauthorizedAccessException(DomainException):
    def __init__(self, message: str = "Unauthorized access"):
        super().__init__(message)


class InvalidCredentialsException(DomainException):
    def __init__(self):
        super().__init__("Invalid email or password")


class InvalidTokenException(DomainException):
    def __init__(self, message: str = "Invalid token"):
        super().__init__(message)