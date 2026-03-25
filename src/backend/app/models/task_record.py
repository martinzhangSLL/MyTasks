"""
任务记录模型

存储任务完成情况的记录，包括完成状态、分值和消费币
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TaskRecord(Base):
    """
    任务记录表

    存储任务完成情况的记录，包括完成状态、分值和消费币
    每条每日任务最多只有一条记录（通过 UNIQUE 约束实现）
    """

    # 表名
    __tablename__ = "task_records"

    # 列定义
    record_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # 关联的每日任务ID，外键，UNIQUE 确保每任务只有一条记录
    daily_task_id: Mapped[int] = mapped_column(
        ForeignKey("daily_tasks.daily_task_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    # 完成状态：
    #   completed=完成
    #   incomplete=未完成
    #   partial=部分完成
    #   skipped=跳过（仅可选任务）
    completion_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # 分值
    # 正数表示奖励分，负数表示扣分
    score: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    # 消费币
    # 计算公式：消费币 = 分值 × 该任务的每分值消费币
    # 正数表示获得消费币，负数表示扣除消费币
    coins: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    # 记录时间
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    # 备注，可选
    # 例如：说明扣分原因
    remark: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )

    # 关系
    daily_task = relationship("DailyTask", back_populates="record")

    def __repr__(self) -> str:
        return f"<TaskRecord(record_id={self.record_id}, status={self.completion_status})>"
