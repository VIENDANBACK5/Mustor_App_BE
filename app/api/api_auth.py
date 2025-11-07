"""
Simple Authentication API - Username/Password with Database
"""
import logging
import time
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, Header, Query
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.model_user import User
from app.schemas.sche_auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse, UpdateUserRequest, ChangePasswordRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth")

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: int, username: str, email: str) -> tuple[str, int]:
    expires_in = settings.ACCESS_TOKEN_EXPIRE_SECONDS
    expire = datetime.utcnow() + timedelta(seconds=expires_in)
    
    payload = {
        "sub": str(user_id),
        "username": username,
        "email": email,
        "exp": expire.timestamp(),
        "iat": time.time()
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.SECURITY_ALGORITHM)
    return token, expires_in


def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.SECURITY_ALGORITHM])
        return payload
    except JWTError:
        return None


def get_current_user(
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None, alias="authorization"),
    token: Optional[str] = Query(None, description="JWT token (alternative to Authorization header)")
) -> User:
    """
    Dependency to extract current user from token
    Accepts token via:
    1. Header: authorization (with or without "Bearer " prefix)
    2. Query param: ?token=xxx
    """
    # Lấy token từ header hoặc query param
    token_str = None
    if authorization:
        # Auto-detect "Bearer " prefix
        if authorization.startswith("Bearer "):
            token_str = authorization.replace("Bearer ", "")
        else:
            token_str = authorization
    elif token:
        token_str = token
    
    if not token_str:
        raise HTTPException(
            status_code=401, 
            detail="Missing token. Provide via 'authorization' header or '?token=' query param"
        )
    
    payload = verify_token(token_str)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = int(payload.get("sub"))
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user


@router.post("/register", response_model=TokenResponse)
async def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """
    Đăng ký tài khoản mới
    
    **Body:**
    - username: Tên đăng nhập (3-50 ký tự)
    - email: Email hợp lệ
    - password: Mật khẩu (min 6 ký tự)
    - full_name: Tên đầy đủ (optional)
    
    **Returns:** JWT token + thông tin user
    """
    # Check username exists
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Check email exists
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    
    # Create new user
    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        is_active=True
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    access_token, expires_in = create_access_token(user.id, user.username, user.email)
    
    user_response = UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        created_at=user.created_at
    )
    
    logger.info(f"User registered: {data.username}")
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=expires_in,
        user=user_response
    )


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Đăng nhập
    
    **Body:**
    - username: Username hoặc email
    - password: Mật khẩu
    
    **Returns:** JWT token + thông tin user
    """
    # Find by username
    user = db.query(User).filter(User.username == data.username).first()
    
    # If not found, try email
    if not user:
        user = db.query(User).filter(User.email == data.username).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account is inactive")
    
    if not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Update last login
    user.last_login = time.time()
    db.commit()
    
    access_token, expires_in = create_access_token(user.id, user.username, user.email)
    
    user_response = UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        created_at=user.created_at
    )
    
    logger.info(f"User logged in: {user.username}")
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=expires_in,
        user=user_response
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Lấy thông tin user hiện tại
    
    **Headers:** Authorization: Bearer {token}
    **Query Param:** ?token={token}
    """
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )


@router.put("/me", response_model=UserResponse)
async def update_me(
    data: UpdateUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin user hiện tại
    
    **Body:**
    - full_name: Họ tên (optional)
    - phone: Số điện thoại (optional)
    - address: Địa chỉ (optional)
    
    **Headers:** Authorization: Bearer {token}
    **Query Param:** ?token={token}
    """
    # Update fields if provided
    if data.full_name is not None:
        current_user.full_name = data.full_name
    if data.phone is not None:
        current_user.phone = data.phone
    if data.address is not None:
        current_user.address = data.address
    
    current_user.updated_at = time.time()
    db.commit()
    db.refresh(current_user)
    
    logger.info(f"User updated profile: {current_user.username}")
    
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )


@router.post("/change-password")
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Đổi mật khẩu người dùng
    
    **Body:**
    - old_password: Mật khẩu hiện tại (min 6 ký tự)
    - new_password: Mật khẩu mới (min 6 ký tự)
    
    **Headers:** Authorization: Bearer {token}
    **Query Param:** ?token={token}
    
    **Returns:** Thông báo thành công
    """
    # Verify old password
    if not verify_password(data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Mật khẩu hiện tại không đúng")
    
    # Check new password is different
    if data.old_password == data.new_password:
        raise HTTPException(status_code=400, detail="Mật khẩu mới phải khác mật khẩu cũ")
    
    # Update password
    current_user.hashed_password = hash_password(data.new_password)
    current_user.updated_at = time.time()
    db.commit()
    
    logger.info(f"User changed password: {current_user.username}")
    
    return {
        "success": True,
        "message": "Đổi mật khẩu thành công"
    }

