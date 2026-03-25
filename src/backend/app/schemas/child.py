"""
孩子 Schema

孩子创建、更新、响应等 Pydantic 模型
"""
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.enums import Gender


class ChildCreate(BaseModel):
    """创建孩子请求"""

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="孩子姓名",
    )
    gender: Optional[Gender] = Field(
        None,
        description="性别：male=男，female=女",
    )
    birth_date: Optional[date] = Field(
        None,
        description="出生日期",
    )


class ChildUpdate(BaseModel):
    """更新孩子请求"""

    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="孩子姓名",
    )
    gender: Optional[Gender] = Field(
        None,
        description="性别：male=男，female=女",
    )
    birth_date: Optional[date] = Field(
        None,
        description="出生日期",
    )


class ChildResponse(BaseModel):
    """孩子响应"""

    child_id: int
    name: str
    gender: Optional[str] = None
    birth_date: Optional[date] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChildWithStatus(ChildResponse):
    """带今日任务完成状态的孩子响应"""

    today_completed: int = Field(0, description="今日已完成任务数")
    today_total: int = Field(0, description="今日总任务数")


class ChildListResponse(BaseModel):
    """孩子列表响应"""

    children: List[ChildWithStatus]
    total: int
