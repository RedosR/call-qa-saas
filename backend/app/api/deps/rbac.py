from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from app.api.deps.auth import get_current_user
from app.models.entities import User
from app.models.enums import ROLE_LABELS, UserRole


def require_roles(*roles: UserRole) -> Callable[[User], User]:
    def _checker(current: User = Depends(get_current_user)) -> User:
        if current.role.code not in roles:
            allowed = ", ".join([ROLE_LABELS[r] for r in roles])
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Недостаточно прав. Требуется роль: {allowed}.",
            )
        return current

    return _checker
