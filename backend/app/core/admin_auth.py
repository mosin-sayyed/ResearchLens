from fastapi import Depends, HTTPException, status

from app.models.user import User
from app.routers.auth import get_current_user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Use on any route that only admins may call. A missing or invalid token
    is rejected with 401 by get_current_user; a normal user gets 403 here."""
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required.")
    return current_user