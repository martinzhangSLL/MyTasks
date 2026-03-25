"""
孩子管理 API

孩子的增删改查接口
"""
from datetime import date
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.models.daily_task import DailyTask
from app.schemas.child import (
    ChildCreate,
    ChildUpdate,
    ChildResponse,
    ChildWithStatus,
    ChildListResponse,
)
from .auth import get_current_user
from app.logger_decorator import log_call
from app.logging_config import api_logger

router = APIRouter()


@router.post("/", response_model=ChildResponse, status_code=status.HTTP_201_CREATED)
@log_call(logger=api_logger)
async def create_child(
    child_data: ChildCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChildResponse:
    """创建孩子"""
    child = Child(
        user_id=current_user.user_id,
        name=child_data.name,
        gender=child_data.gender,
        birth_date=child_data.birth_date,
    )
    db.add(child)
    await db.commit()
    await db.refresh(child)
    return ChildResponse.model_validate(child)


@router.get("/", response_model=ChildListResponse)
@log_call(logger=api_logger)
async def list_children(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChildListResponse:
    """获取孩子列表"""
    today = date.today()

    result = await db.execute(
        select(
            Child,
            func.count(DailyTask.daily_task_id).label("total"),
            func.sum(
                case(
                    (DailyTask.completion_status.in_(["completed", "skipped"]), 1),
                    else_=0,
                )
            ).label("completed"),
        )
        .outerjoin(DailyTask, (Child.child_id == DailyTask.child_id) & (DailyTask.task_date == today))
        .where(Child.user_id == current_user.user_id)
        .group_by(Child.child_id)
    )
    rows = result.all()

    children_with_status = []
    for row in rows:
        child = row[0]
        children_with_status.append(
            ChildWithStatus(
                child_id=child.child_id,
                name=child.name,
                gender=child.gender,
                birth_date=child.birth_date,
                created_at=child.created_at,
                today_completed=int(row.completed or 0),
                today_total=int(row.total or 0),
            )
        )

    return ChildListResponse(children=children_with_status, total=len(children_with_status))


@router.get("/{child_id}", response_model=ChildResponse)
@log_call(logger=api_logger)
async def get_child(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChildResponse:
    """获取孩子详情"""
    result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    child = result.scalar_one_or_none()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )
    return ChildResponse.model_validate(child)


@router.put("/{child_id}", response_model=ChildResponse)
@log_call(logger=api_logger)
async def update_child(
    child_id: int,
    child_data: ChildUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChildResponse:
    """更新孩子信息"""
    result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    child = result.scalar_one_or_none()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    update_data = child_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(child, field, value)

    await db.commit()
    await db.refresh(child)
    return ChildResponse.model_validate(child)


@router.delete("/{child_id}", status_code=status.HTTP_204_NO_CONTENT)
@log_call(logger=api_logger)
async def delete_child(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """删除孩子"""
    result = await db.execute(
        select(Child).where(
            Child.child_id == child_id,
            Child.user_id == current_user.user_id,
        )
    )
    child = result.scalar_one_or_none()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在",
        )

    await db.delete(child)
    await db.commit()
