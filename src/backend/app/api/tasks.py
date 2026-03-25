"""
每日任务 API

每日任务的加载、记录、状态更新接口
"""
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.models.template import TaskTemplate, TemplateItem
from app.models.daily_task import DailyTask
from app.models.task_record import TaskRecord
from app.schemas.daily_task import (
    DailyTaskResponse,
    DailyTaskSummary,
    DailyTaskListResponse,
    TaskRecordCreate,
    TaskRecordUpdate,
    TaskRecordResponse,
    OptionalTaskCreate,
)
from .auth import get_current_user
from app.logger_decorator import log_call, logCalculation
from app.logging_config import api_logger, service_logger

router = APIRouter()


@logCalculation(logger=service_logger)
def _calculate_coins(score: float, score_type: str, coins_per_score: float) -> float:
    """
    计算消费币

    奖励分得正 coins，扣分得负 coins
    """
    if score_type == "reward":
        return score * float(coins_per_score)
    else:
        return score * float(coins_per_score) * -1


async def _get_daily_tasks_summary(
    child_id: int,
    task_date: date,
    db: AsyncSession,
) -> tuple:
    """获取每日任务列表和汇总的内部函数"""
    tasks_result = await db.execute(
        select(DailyTask)
        .options(selectinload(DailyTask.record))
        .where(
            DailyTask.child_id == child_id,
            DailyTask.task_date == task_date,
        )
    )
    tasks = tasks_result.scalars().all()

    task_responses = []
    total_reward = 0.0
    total_penalty = 0.0
    total_coins = 0.0
    completed_count = 0

    for task in tasks:
        record = None
        if task.record:
            record = TaskRecordResponse.model_validate(task.record)

        task_responses.append(
            DailyTaskResponse(
                daily_task_id=task.daily_task_id,
                task_name=task.task_name,
                score_type=task.score_type,
                coins_per_score=task.coins_per_score,
                is_optional=task.is_optional,
                record=record,
            )
        )

        if task.score_type == "reward":
            total_reward += task.score or 0
        else:
            total_penalty += abs(task.score or 0)
        total_coins += task.coins or 0

        if task.completion_status in ("completed", "skipped"):
            completed_count += 1

    summary = DailyTaskSummary(
        total_reward_score=total_reward,
        total_penalty_score=total_penalty,
        total_coins=total_coins,
        completed_count=completed_count,
        total_count=len(tasks),
    )

    return task_responses, summary


@router.get("/daily/{child_id}", response_model=DailyTaskListResponse)
@log_call(logger=api_logger)
async def get_daily_tasks(
    child_id: int,
    task_date: Optional[date] = Query(None, description="任务日期，默认为今天"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DailyTaskListResponse:
    """获取指定孩子指定日期的每日任务"""
    if task_date is None:
        task_date = date.today()

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    child = child_result.scalar_one_or_none()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    task_responses, summary = await _get_daily_tasks_summary(child_id, task_date, db)

    return DailyTaskListResponse(
        date=task_date,
        tasks=task_responses,
        summary=summary,
    )


@router.post("/daily/{child_id}/load", response_model=DailyTaskListResponse, status_code=status.HTTP_201_CREATED)
@log_call(logger=api_logger)
async def load_daily_tasks(
    child_id: int,
    task_date: Optional[date] = Query(None, description="任务日期，默认为今天"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DailyTaskListResponse:
    """从模板加载指定日期的每日任务"""
    if task_date is None:
        task_date = date.today()

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    child = child_result.scalar_one_or_none()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    existing_result = await db.execute(
        select(DailyTask.daily_task_id).where(
            DailyTask.child_id == child_id,
            DailyTask.task_date == task_date,
        )
    )
    if existing_result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该日期的任务已加载",
        )

    template_result = await db.execute(
        select(TaskTemplate).where(TaskTemplate.child_id == child_id)
    )
    template = template_result.scalars().first()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未找到任务模板",
        )

    items_result = await db.execute(
        select(TemplateItem)
        .where(TemplateItem.template_id == template.template_id)
        .order_by(TemplateItem.sort_order)
    )
    items = items_result.scalars().all()

    if not items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="模板中没有任务项",
        )

    for item in items:
        daily_task = DailyTask(
            child_id=child_id,
            task_date=task_date,
            template_item_id=item.item_id if not item.is_required else None,
            task_name=item.task_name,
            score_type=item.score_type,
            coins_per_score=item.coins_per_score,
            is_optional=False,
            completion_status="pending",
            score=0,
            coins=0,
        )
        db.add(daily_task)

    await db.commit()
    return await get_daily_tasks(child_id, task_date, current_user, db)


@router.post("/daily/{child_id}/optional", response_model=DailyTaskResponse, status_code=status.HTTP_201_CREATED)
@log_call(logger=api_logger)
async def add_optional_task(
    child_id: int,
    task_data: OptionalTaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DailyTaskResponse:
    """为指定孩子添加可选任务"""
    child_result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    child = child_result.scalar_one_or_none()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    daily_task = DailyTask(
        child_id=child_id,
        task_date=date.today(),
        task_name=task_data.task_name,
        score_type=task_data.score_type,
        coins_per_score=task_data.coins_per_score,
        is_optional=True,
        completion_status="pending",
        score=0,
        coins=0,
    )
    db.add(daily_task)
    await db.commit()
    await db.refresh(daily_task)

    return DailyTaskResponse(
        daily_task_id=daily_task.daily_task_id,
        task_name=daily_task.task_name,
        score_type=daily_task.score_type,
        coins_per_score=daily_task.coins_per_score,
        is_optional=daily_task.is_optional,
        record=None,
    )


@router.put("/daily/{daily_task_id}/record", response_model=TaskRecordResponse)
@log_call(logger=api_logger)
async def update_task_record(
    daily_task_id: int,
    record_data: TaskRecordCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TaskRecordResponse:
    """记录任务完成状态"""
    result = await db.execute(
        select(DailyTask).where(DailyTask.daily_task_id == daily_task_id)
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == task.child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作此任务",
        )

    score = float(record_data.score)
    coins = _calculate_coins(score, task.score_type, task.coins_per_score)

    task.completion_status = record_data.completion_status
    task.score = score
    task.coins = coins

    record = TaskRecord(
        daily_task_id=daily_task_id,
        completion_status=record_data.completion_status,
        score=score,
        coins=coins,
        remark=record_data.remark,
    )
    db.add(record)

    await db.commit()
    await db.refresh(record)
    return TaskRecordResponse.model_validate(record)


@router.get("/records/{child_id}", response_model=List[TaskRecordResponse])
@log_call(logger=api_logger)
async def get_task_records(
    child_id: int,
    task_date: Optional[date] = Query(None, description="任务日期"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[TaskRecordResponse]:
    """获取任务记录"""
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

    query = select(TaskRecord).join(DailyTask).where(DailyTask.child_id == child_id)

    if task_date:
        query = query.where(DailyTask.task_date == task_date)

    result = await db.execute(query.order_by(TaskRecord.recorded_at.desc()))
    records = result.scalars().all()

    return [TaskRecordResponse.model_validate(r) for r in records]
