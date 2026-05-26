from enum import Enum
from fastapi import status

class app_status(Enum):
    SUCCESS = status.HTTP_200_OK, "Success", "Request was successful."

    ERROR_400_BAD_REQUEST = status.HTTP_400_BAD_REQUEST, "Bad Request", "The request could not be understood or was missing required parameters."
    ERROR_401_UNAUTHORIZED = status.HTTP_401_UNAUTHORIZED, "Unauthorized", "Authentication failed or user does not have permissions for the requested operation."
    ERROR_401_AUTHENTICATED_FAILED = status.HTTP_401_UNAUTHORIZED, "Authentication Failed", "Invalid email/username or password."
    ERROR_401_TOKEN_EXPIRED = status.HTTP_401_UNAUTHORIZED, "Token Expired", "The provided token has expired."
    ERROR_401_INVALID_TOKEN = status.HTTP_401_UNAUTHORIZED, "Invalid Token", "The provided token is invalid."
    ERROR_403_FORBIDDEN = status.HTTP_403_FORBIDDEN, "Forbidden", "Authentication succeeded but authenticated user does not have access to the requested resource."
    ERROR_404_NOT_FOUND = status.HTTP_404_NOT_FOUND, "Not Found", "The requested resource could not be found."
    
    ERROR_500_INTERNAL_SERVER_ERROR = status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal Server Error", "An unexpected error occurred on the server side."

    @property
    def code(self):
        return self.value[0]
    
    @property
    def name(self):
        return self.value[1]
    
    @property
    def description(self):
        return self.value[2]