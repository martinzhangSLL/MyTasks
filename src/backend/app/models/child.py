"""
孩子模型

存储孩子的基本信息，关联到家长用户
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Child(Base):
    """
    孩子表

    存储孩子的基本信息，关联到家长用户
    """

    # 表名
    __tablename__ = "children"

    # 列定义
    child_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # 关联的家长用户ID，外键
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 孩子姓名，不能为空
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # 性别：male=男，female=女，可为空
    gender: Mapped[Optional[str]] = mapped_column(
        String(10),
        nullable=True,
    )

    # 出生日期，格式 YYYY-MM-DD
    birth_date: Mapped[Optional[datetime]] = mapped_column(
        Date,
        nullable=True,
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
    user = relationship("User", back_populates="children")
    task_template = relationship(
        "TaskTemplate",
        back_populates="child",
        uselist=False,
        cascade="all, delete-orphan",
    )
    daily_tasks = relationship(
        "DailyTask",
        back_populates="child",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Child(child_id={self.child_id}, name={self.name})>"
