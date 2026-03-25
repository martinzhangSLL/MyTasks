"""
每日任务 Schema

每日任务、任务记录等 Pydantic 模型
"""
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.enums import CompletionStatus, ScoreType


class TaskRecordResponse(BaseModel):
    """任务记录响应"""

    record_id: int
    completion_status: str
    score: float
    coins: float
    recorded_at: datetime
    remark: Optional[str] = None

    model_config = {"from_attributes": True}


class DailyTaskResponse(BaseModel):
    """每日任务响应"""

    daily_task_id: int
    task_name: str
    score_type: str
    coins_per_score: float
    is_optional: bool
    record: Optional[TaskRecordResponse] = None

    model_config = {"from_attributes": True}


class DailyTaskSummary(BaseModel):
    """每日任务汇总"""

    total_reward_score: float = Field(0, description="奖励分合计")
    total_penalty_score: float = Field(0, description="扣分合计")
    total_coins: float = Field(0, description="消费币合计")
    completed_count: int = Field(0, description="已完成任务数")
    total_count: int = Field(0, description="总任务数")


class DailyTaskListResponse(BaseModel):
    """每日任务列表响应"""

    date: date
    tasks: List[DailyTaskResponse]
    summary: DailyTaskSummary


class TaskRecordCreate(BaseModel):
    """任务记录创建请求"""

    completion_status: CompletionStatus = Field(
        ...,
        description="完成状态：completed=完成，incomplete=未完成，partial=部分完成，skipped=跳过",
    )
    score: float = Field(
        0,
        description="分值，正数为奖励分，负数为扣分",
    )
    remark: Optional[str] = Field(
        None,
        description="备注",
    )


class TaskRecordUpdate(BaseModel):
    """任务记录更新请求"""

    completion_status: Optional[CompletionStatus] = Field(
        None,
        description="完成状态：completed=完成，incomplete=未完成，partial=部分完成，skipped=跳过",
    )
    score: Optional[float] = Field(
        None,
        description="分值，正数为奖励分，负数为扣分",
    )
    remark: Optional[str] = Field(
        None,
        description="备注",
    )


class OptionalTaskCreate(BaseModel):
    """可选任务创建请求"""

    task_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="任务名称",
    )
    score_type: ScoreType = Field(
        ...,
        description="分值类型：reward=奖励分，penalty=扣分",
    )
    coins_per_score: float = Field(
        ...,
        gt=0,
        description="每分值消费币，必须大于0",
    )
