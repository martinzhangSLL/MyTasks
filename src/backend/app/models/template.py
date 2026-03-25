"""
任务模板模型

存储每个孩子的每日任务模板配置
"""
from datetime import datetime
from typing import List

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TaskTemplate(Base):
    """
    任务模板表

    存储每个孩子的每日任务模板配置
    每个孩子只能有一个任务模板（通过 UNIQUE 约束实现）
    """

    # 表名
    __tablename__ = "task_templates"

    # 列定义
    template_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # 关联的孩子ID，外键，UNIQUE 确保每孩子只有一个模板
    child_id: Mapped[int] = mapped_column(
        ForeignKey("children.child_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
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
    child = relationship("Child", back_populates="task_template")
    items = relationship(
        "TemplateItem",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="TemplateItem.sort_order",
    )

    def __repr__(self) -> str:
        return f"<TaskTemplate(template_id={self.template_id}, child_id={self.child_id})>"


class TemplateItem(Base):
    """
    模板任务项表

    存储任务模板中的具体任务项配置
    """

    # 表名
    __tablename__ = "template_items"

    # 列定义
    item_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # 关联的模板ID，外键
    template_id: Mapped[int] = mapped_column(
        ForeignKey("task_templates.template_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 任务名称，如"整理房间"、"按时睡觉"
    task_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    # 分值类型：reward=奖励分（正分），penalty=扣分（负分）
    score_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # 每分值对应的消费币数量，存储为正数
    coins_per_score: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    # 是否为每日必须任务：1=必须，0=可选
    # 可选任务不存储在此表，由家长在每日任务中自行添加
    is_required: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    # 排序顺序，用于显示时的排列
    sort_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    # 关系
    template = relationship("TaskTemplate", back_populates="items")
    daily_tasks = relationship(
        "DailyTask",
        back_populates="template_item",
    )

    def __repr__(self) -> str:
        return f"<TemplateItem(item_id={self.item_id}, task_name={self.task_name})>"
