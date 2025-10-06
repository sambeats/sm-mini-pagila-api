from fastapi import Security, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from core.config import settings

security = HTTPBearer()

async def get_token_header(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    """Validate Bearer token."""
    if credentials.credentials != settings.DVD_ADMIN_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    return credentials.credentials