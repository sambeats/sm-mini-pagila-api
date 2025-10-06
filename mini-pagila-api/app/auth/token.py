from typing import Optional
from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from core.config import settings

class DVDAdminAuth(HTTPBearer):
    """Authentication middleware for DVD admin token."""
    
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> Optional[HTTPAuthorizationCredentials]:
        """Validate the DVD admin token."""
        credentials: HTTPAuthorizationCredentials = await super().__call__(request)
        
        if credentials:
            if not self.verify_token(credentials.credentials):
                raise HTTPException(
                    status_code=403,
                    detail="Invalid authentication token"
                )
            return credentials
        else:
            raise HTTPException(
                status_code=401,
                detail="Invalid authorization code."
            )
    
    def verify_token(self, token: str) -> bool:
        """Verify that the token matches the DVD admin token."""
        return token == settings.DVD_ADMIN_TOKEN

# Create an instance for use in routes
dvd_admin_auth = DVDAdminAuth()