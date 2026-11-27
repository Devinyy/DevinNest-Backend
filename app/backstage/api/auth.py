from fastapi import APIRouter, HTTPException, Depends, Header
from sqlalchemy.orm import Session
from app.backstage.schemas import LoginRequest, LoginResponse, UserInfo, ApiResponse, ChangePasswordRequest
from app.core.database import get_db
from app.models import User
from app.core.security import get_public_key, decrypt_password
from app.backstage.auth_service import pwd_context, validate_password_policy

router = APIRouter()


def _make_access_token(user_id: str) -> str:
    # Keep the existing token format while the application is on its legacy auth scheme.
    return f"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.user_{user_id}"

@router.get("/public-key", response_model=ApiResponse[dict], summary="获取RSA公钥")
async def get_rsa_public_key():
    """
    获取RSA公钥，用于前端登录时加密密码。
    """
    return ApiResponse(data={"publicKey": get_public_key()})

@router.post("/login", response_model=ApiResponse[LoginResponse], summary="用户登录")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    用户名密码登录，获取 Token。
    密码应使用公钥加密（可选，支持明文兼容）。
    """
    user = db.query(User).filter(User.username == request.username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Try to decrypt password
    password = decrypt_password(request.password)
    
    if not pwd_context.verify(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Password not match")

    # Generate a fake token (In production, use JWT with expiration)
    token = _make_access_token(user.id)
    
    user_info = UserInfo(
        id=user.id,
        username=user.username,
        avatar=user.avatar or ""
    )
    
    return ApiResponse(data=LoginResponse(token=token, userInfo=user_info))


@router.post("/change-password", response_model=ApiResponse[dict], summary="修改当前管理员密码")
async def change_password(
    request: ChangePasswordRequest,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")

    token = authorization.removeprefix("Bearer ").strip()
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin or token != _make_access_token(admin.id):
        raise HTTPException(status_code=401, detail="Invalid authentication token")

    try:
        current_password = decrypt_password(request.currentPassword, allow_plaintext=False)
        new_password = decrypt_password(request.newPassword, allow_plaintext=False)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Passwords must be RSA encrypted") from exc
    if not pwd_context.verify(current_password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Current password is incorrect")
    if not validate_password_policy(new_password):
        raise HTTPException(status_code=422, detail="New password must be between 12 and 72 UTF-8 bytes")
    if pwd_context.verify(new_password, admin.password_hash):
        raise HTTPException(status_code=400, detail="New password must differ from the current password")

    admin.password_hash = pwd_context.hash(new_password)
    db.add(admin)
    db.commit()
    return ApiResponse(message="Password changed successfully", data={"changed": True})

@router.get("/me", response_model=ApiResponse[UserInfo], summary="获取当前用户信息")
async def get_current_user_info(db: Session = Depends(get_db)):
    """
    校验 Token 有效性并获取用户信息。
    In a real app, you would decode the token to get the user ID.
    """
    # Hardcoded to return the Devin user for now as we don't have full JWT Middleware yet
    user = db.query(User).filter(User.username == "admin").first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
        
    return ApiResponse(data=UserInfo(
        id=user.id,
        username=user.username,
        avatar=user.avatar or ""
    ))

@router.post("/logout", response_model=ApiResponse[dict], summary="退出登录")
async def logout():
    """
    退出登录 (Client side clears token).
    """
    return ApiResponse(message="Logged out successfully")
