from fastapi import status


class AppException(Exception):
    """Base class for application-specific exceptions."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "APPLICATION_ERROR"
    message = "An application error occurred"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.message
        super().__init__(self.message)


class InvalidCredentialsError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "INVALID_CREDENTIALS"
    message = "Invalid email or password"


class InvalidRefreshTokenError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "INVALID_REFRESH_TOKEN"
    message = "Invalid or expired refresh token"


class EmailAlreadyRegisteredError(AppException):
    status_code = status.HTTP_409_CONFLICT
    error_code = "EMAIL_ALREADY_REGISTERED"
    message = "Email is already registered"


class InvalidCurrentPasswordError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "INVALID_CURRENT_PASSWORD"
    message = "Current password is incorrect"


class UserNotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "USER_NOT_FOUND"
    message = "User not found"
