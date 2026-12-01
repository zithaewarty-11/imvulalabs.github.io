from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.core.permissions import require_admin
from app.core.audit import record_audit
from app.deps import get_current_user
from app.models.user import Organisation, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut, UserRoleUpdate

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    org = Organisation(name=body.organisation_name)
    db.add(org)
    db.flush()

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        role="owner",
        org_id=org.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return TokenResponse(access_token=create_access_token(user.id, user.org_id))


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return TokenResponse(access_token=create_access_token(user.id, user.org_id))




@router.get("/users")
def list_org_users(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List all users in the current organisation (for assigning asset owners)."""
    users = db.query(User).filter(User.org_id == user.org_id).all()
    return [{"id": u.id, "email": u.email, "role": u.role} for u in users]




@router.patch("/users/{user_id}/role", response_model=UserOut)
def update_user_role(
    user_id: int,
    body: UserRoleUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    require_admin(user)
    target_user = db.get(User, user_id)
    if not target_user or target_user.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="User not found")
    if target_user.id == user.id:
        raise HTTPException(status_code=400, detail="You cannot change your own role")
        
    target_user.role = body.role
    record_audit(db, org_id=user.org_id, actor_id=user.id, action="user.role_changed", target_type="user", target_id=target_user.id, details=f"Changed to {body.role}")
    db.commit()
    db.refresh(target_user)
    return target_user


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
