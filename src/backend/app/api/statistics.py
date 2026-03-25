"""
统计 API

每日本、周统计、历史统计接口
"""
from datetime import date, timedelta, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, case

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.models.daily_task import DailyTask
from app.schemas.statistics import (
    DailyStatResponse,
    WeeklyStatResponse,
    WeeklyStatDetail,
    WeeklyStatSummary,
    HistoryStatResponse,
)
from .auth import get_current_user
from app.logger_decorator import log_call
from app.logging_config import api_logger

router = APIRouter()


@router.get("/daily/{child_id}", response_model=DailyStatResponse)
@log_call(logger=api_logger)
async def get_daily_stat(
    child_id: int,
    stat_date: Optional[date] = Query(None, description="统计日期，默认为今天"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DailyStatResponse:
    """获取指定孩子指定日期的统计"""
    if stat_date is None:
        stat_date = date.today()

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    result = await db.execute(
        select(
            func.count(DailyTask.daily_task_id).label("total_count"),
            func.sum(
                case(
                    (DailyTask.score_type == "reward", DailyTask.score),
                    else_=0,
                )
            ).label("reward_score"),
            func.sum(
                case(
                    (DailyTask.score_type == "penalty", func.abs(DailyTask.score)),
                    else_=0,
                )
            ).label("penalty_score"),
            func.sum(DailyTask.coins).label("total_coins"),
            func.sum(
                case(
                    (DailyTask.completion_status.in_(["completed", "skipped"]), 1),
                    else_=0,
                )
            ).label("completed_count"),
        ).where(
            DailyTask.child_id == child_id,
            DailyTask.task_date == stat_date,
        )
    )
    row = result.one()

    return DailyStatResponse(
        date=stat_date,
        reward_score=float(row.reward_score or 0),
        penalty_score=float(row.penalty_score or 0),
        coins=float(row.total_coins or 0),
        completed_count=int(row.completed_count or 0),
        total_count=int(row.total_count or 0),
    )


@router.get("/weekly/{child_id}", response_model=WeeklyStatResponse)
@log_call(logger=api_logger)
async def get_weekly_stat(
    child_id: int,
    week_start: Optional[date] = Query(None, description="周开始日期"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> WeeklyStatResponse:
    """获取指定孩子本周统计"""
    child_result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    if week_start is None:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

    week_end = week_start + timedelta(days=6)

    result = await db.execute(
        select(
            DailyTask.task_date,
            func.count(DailyTask.daily_task_id).label("total_count"),
            func.sum(
                case(
                    (DailyTask.score_type == "reward", DailyTask.score),
                    else_=0,
                )
            ).label("reward_score"),
            func.sum(
                case(
                    (DailyTask.score_type == "penalty", func.abs(DailyTask.score)),
                    else_=0,
                )
            ).label("penalty_score"),
            func.sum(DailyTask.coins).label("total_coins"),
            func.sum(
                case(
                    (DailyTask.completion_status.in_(["completed", "skipped"]), 1),
                    else_=0,
                )
            ).label("completed_count"),
        )
        .where(
            DailyTask.child_id == child_id,
            DailyTask.task_date >= week_start,
            DailyTask.task_date <= week_end,
        )
        .group_by(DailyTask.task_date)
        .order_by(DailyTask.task_date)
    )
    rows = result.all()

    row_dict = {r.task_date: r for r in rows}

    daily_details: List[WeeklyStatDetail] = []
    total_reward = 0.0
    total_penalty = 0.0
    total_coins = 0.0

    for i in range(7):
        day = week_start + timedelta(days=i)
        if day in row_dict:
            r = row_dict[day]
            day_reward = float(r.reward_score or 0)
            day_penalty = float(r.penalty_score or 0)
            day_coins = float(r.total_coins or 0)
            day_completed = int(r.completed_count or 0)
            day_total = int(r.total_count or 0)
        else:
            day_reward = 0.0
            day_penalty = 0.0
            day_coins = 0.0
            day_completed = 0
            day_total = 0

        total_reward += day_reward
        total_penalty += day_penalty
        total_coins += day_coins

        daily_details.append(
            WeeklyStatDetail(
                date=day,
                reward_score=day_reward,
                penalty_score=day_penalty,
                coins=day_coins,
                completed_count=day_completed,
                total_count=day_total,
            )
        )

    return WeeklyStatResponse(
        start_date=week_start,
        end_date=week_end,
        summary=WeeklyStatSummary(
            total_reward_score=total_reward,
            total_penalty_score=total_penalty,
            total_coins=total_coins,
        ),
        daily=daily_details,
    )


@router.get("/history/{child_id}", response_model=HistoryStatResponse)
@log_call(logger=api_logger)
async def get_history_stat(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> HistoryStatResponse:
    """获取指定孩子的历史累计统计"""
    child_result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    result = await db.execute(
        select(
            func.count(DailyTask.daily_task_id).label("total_count"),
            func.sum(
                case(
                    (DailyTask.score_type == "reward", DailyTask.score),
                    else_=0,
                )
            ).label("reward_score"),
            func.sum(
                case(
                    (DailyTask.score_type == "penalty", func.abs(DailyTask.score)),
                    else_=0,
                )
            ).label("penalty_score"),
            func.sum(DailyTask.coins).label("total_coins"),
            func.sum(
                case(
                    (DailyTask.completion_status.in_(["completed", "skipped"]), 1),
                    else_=0,
                )
            ).label("completed_count"),
        ).where(DailyTask.child_id == child_id)
    )
    row = result.one()

    return HistoryStatResponse(
        total_reward_score=float(row.reward_score or 0),
        total_penalty_score=float(row.penalty_score or 0),
        total_coins=float(row.total_coins or 0),
        total_completed=int(row.completed_count or 0),
        total_tasks=int(row.total_count or 0),
    )
