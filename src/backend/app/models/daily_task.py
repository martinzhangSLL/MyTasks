"""
每日任务模型

存储每日生成的任务列表，包含必须任务和可选任务
"""
from datetime import datetime, date
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Numeric, String, func, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DailyTask(Base):
    """
    每日任务表

    存储每日生成的任务列表，包含必须任务和可选任务
    任务生成后，任务名称和分值配置会快照到本表
    """

    # 表名
    __tablename__ = "daily_tasks"

    # 列定义
    daily_task_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # 关联的孩子ID，外键
    child_id: Mapped[int] = mapped_column(
        ForeignKey("children.child_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 任务日期，格式 YYYY-MM-DD
    task_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    # 关联的模板任务项ID，外键
    # 可为空：可选任务没有关联的模板项
    template_item_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("template_items.item_id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # 任务名称快照
    # 存储生成时的任务名称，支持后续模板修改不影响当日任务
    task_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    # 分值类型：reward=奖励分，penalty=扣分
    score_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # 每分值消费币快照
    # 存储生成时的兑换比例
    coins_per_score: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    # 是否为可选任务：1=可选，0=必须
    is_optional: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    # 完成状态：pending=待完成，completed=完成，incomplete=未完成，partial=部分完成，skipped=跳过
    completion_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending",
        index=True,
    )

    # 分值快照（正数表示奖励分，负数表示扣分）
    score: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    # 消费币快照（计算公式：分值 × 每分值消费币）
    coins: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    # 关系
    child = relationship("Child", back_populates="daily_tasks")
    template_item = relationship("TemplateItem", back_populates="daily_tasks")
    record = relationship(
        "TaskRecord",
        back_populates="daily_task",
        uselist=False,
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_daily_tasks_child_date", "child_id", "task_date"),
    )

    def __repr__(self) -> str:
        return f"<DailyTask(daily_task_id={self.daily_task_id}, task_name={self.task_name})>"
