"""
任务模板 Schema

模板项创建、更新、响应等 Pydantic 模型
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.enums import ScoreType


class TemplateItemCreate(BaseModel):
    """模板任务项创建请求"""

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
    is_required: bool = Field(
        True,
        description="是否为必须任务",
    )
    sort_order: int = Field(
        0,
        description="排序顺序",
    )


class TemplateItemUpdate(BaseModel):
    """模板任务项更新请求"""

    task_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="任务名称",
    )
    score_type: Optional[ScoreType] = Field(
        None,
        description="分值类型：reward=奖励分，penalty=扣分",
    )
    coins_per_score: Optional[float] = Field(
        None,
        gt=0,
        description="每分值消费币，必须大于0",
    )
    sort_order: Optional[int] = Field(
        None,
        description="排序顺序",
    )


class TemplateItemResponse(BaseModel):
    """模板任务项响应"""

    item_id: int
    task_name: str
    score_type: str
    coins_per_score: float
    is_required: bool
    sort_order: int
    created_at: datetime

    model_config = {"from_attributes": True}


class TemplateCreate(BaseModel):
    """任务模板创建请求"""

    items: List[TemplateItemCreate] = Field(
        ...,
        min_length=1,
        description="模板任务项列表，至少1项",
    )


class TemplateResponse(BaseModel):
    """任务模板响应"""

    template_id: int
    child_id: int
    created_at: datetime
    updated_at: datetime
    items: List[TemplateItemResponse] = []

    model_config = {"from_attributes": True}
