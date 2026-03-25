"""
用户模型

存储家长账号信息
"""
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    """
    用户表（家长账号）

    存储家长的登录账号信息
    """

    # 表名
    __tablename__ = "users"

    # 列定义
    user_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # 用户名，唯一，用于登录，最大长度50字符
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    # 密码哈希，使用 bcrypt 加密，固定60字符
    password_hash: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )

    # 用户角色：parent=家长，admin=管理员
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="parent",
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    # 更新时间
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # 关系
    children = relationship(
        "Child",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<User(user_id={self.user_id}, username={self.username})>"
