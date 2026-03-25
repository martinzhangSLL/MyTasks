"""
统计 Schema

统计响应等 Pydantic 模型
"""
from datetime import date
from typing import List

from pydantic import BaseModel, Field


class DailyStatResponse(BaseModel):
    """当日统计响应"""

    date: date
    reward_score: float = Field(0, description="奖励分")
    penalty_score: float = Field(0, description="扣分")
    coins: float = Field(0, description="消费币")
    completed_count: int = Field(0, description="已完成任务数")
    total_count: int = Field(0, description="总任务数")


class WeeklyStatDetail(BaseModel):
    """周统计每日明细"""

    date: date
    reward_score: float = Field(0, description="奖励分")
    penalty_score: float = Field(0, description="扣分")
    coins: float = Field(0, description="消费币")
    completed_count: int = Field(0, description="已完成任务数")
    total_count: int = Field(0, description="总任务数")


class WeeklyStatSummary(BaseModel):
    """周统计汇总"""

    total_reward_score: float = Field(0, description="奖励分合计")
    total_penalty_score: float = Field(0, description="扣分合计")
    total_coins: float = Field(0, description="消费币合计")


class WeeklyStatResponse(BaseModel):
    """周统计响应"""

    start_date: date
    end_date: date
    summary: WeeklyStatSummary
    daily: List[WeeklyStatDetail]


class HistoryStatResponse(BaseModel):
    """历史统计响应"""

    total_reward_score: float = Field(0, description="历史奖励分累计")
    total_penalty_score: float = Field(0, description="历史扣分累计")
    total_coins: float = Field(0, description="历史消费币累计")
    total_completed: int = Field(0, description="累计完成任务数")
    total_tasks: int = Field(0, description="累计总任务数")
