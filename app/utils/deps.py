from fastapi import Header, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, UserRole

def get_current_user(
    db: Session = Depends(get_db),
    x_user_id: str = Header(...),
    x_role: str = Header(...)
):
    user = db.query(User).filter(User.id == int(x_user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Optional: Verify header role matches DB role for consistency
    if user.role != x_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role mismatch between header and database"
        )
        
    return user

def RoleChecker(allowed_roles: list[UserRole]):
    def checker(user: User = Depends(get_current_user)):
        # We already verified the role in get_current_user or can do it here
        if user.role not in [role.value for role in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {user.role} is not authorized."
            )
        return user
    return checker
