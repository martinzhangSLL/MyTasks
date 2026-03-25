"""
认证服务

用户创建、认证、Token 管理
"""
import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import jwt, JWTError

from app.config import settings
from app.models.user import User
from app.schemas.user import UserCreate
from app.logger_decorator import log_call, logCalculation
from app.logging_config import service_logger


class AuthService:
    ALGORITHM = settings.JWT_ALGORITHM

    @staticmethod
    @log_call(logger=service_logger)
    def hash_password(password: str) -> str:
        """密码哈希"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode(), salt).decode()

    @staticmethod
    @log_call(logger=service_logger)
    def verify_password(password: str, hashed: str) -> bool:
        """验证密码"""
        return bcrypt.checkpw(password.encode(), hashed.encode())

    @staticmethod
    @log_call(logger=service_logger)
    async def create_user(db, user_data: UserCreate) -> User:
        """创建用户"""
        user = User(
            username=user_data.username,
            password_hash=AuthService.hash_password(user_data.password),
            role="parent",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    @log_call(logger=service_logger)
    async def authenticate_user(db, username: str, password: str) -> Optional[User]:
        """验证用户登录"""
        result = await db.execute(
            select(User).where(User.username == username.lower())
        )
        user = result.scalar_one_or_none()
        if not user:
            return None
        if not AuthService.verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    @log_call(logger=service_logger)
    def create_access_token(user: User) -> str:
        """创建访问令牌"""
        expire = datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRE_HOURS)
        to_encode = {
            "sub": str(user.user_id),
            "exp": expire,
        }
        return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=AuthService.ALGORITHM)

    @staticmethod
    @log_call(logger=service_logger)
    async def verify_token(token: str) -> Optional[int]:
        """验证并解析 Token"""
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[AuthService.ALGORITHM])
            user_id = payload.get("sub")
            if user_id is None:
                return None
            return int(user_id)
        except JWTError:
            return None


from sqlalchemy import select
