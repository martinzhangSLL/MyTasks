"""
任务模板 API

模板的增删改查接口
"""
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.models.template import TaskTemplate, TemplateItem
from app.schemas.template import (
    TemplateCreate,
    TemplateItemCreate,
    TemplateItemUpdate,
    TemplateItemResponse,
    TemplateResponse,
)
from .auth import get_current_user
from app.logger_decorator import log_call
from app.logging_config import api_logger

router = APIRouter()


@router.post("/{child_id}", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
@log_call(logger=api_logger)
async def create_template(
    child_id: int,
    template_data: TemplateCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TemplateResponse:
    """为指定孩子创建任务模板"""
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

    template = TaskTemplate(
        child_id=child_id,
    )
    db.add(template)
    await db.flush()

    for item_data in template_data.items:
        item = TemplateItem(
            template_id=template.template_id,
            task_name=item_data.task_name,
            score_type=item_data.score_type,
            coins_per_score=item_data.coins_per_score,
            is_required=item_data.is_required,
            sort_order=item_data.sort_order,
        )
        db.add(item)

    await db.commit()
    await db.refresh(template)

    items_result = await db.execute(
        select(TemplateItem)
        .where(TemplateItem.template_id == template.template_id)
        .order_by(TemplateItem.sort_order)
    )
    items = items_result.scalars().all()

    return TemplateResponse(
        template_id=template.template_id,
        child_id=template.child_id,
        created_at=template.created_at,
        updated_at=template.updated_at,
        items=[TemplateItemResponse.model_validate(i) for i in items],
    )


@router.get("/child/{child_id}", response_model=List[TemplateResponse])
@log_call(logger=api_logger)
async def list_templates(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[TemplateResponse]:
    """获取指定孩子的所有模板"""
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
        select(TaskTemplate).where(TaskTemplate.child_id == child_id)
    )
    templates = result.scalars().all()

    responses = []
    for template in templates:
        items_result = await db.execute(
            select(TemplateItem)
            .where(TemplateItem.template_id == template.template_id)
            .order_by(TemplateItem.sort_order)
        )
        items = items_result.scalars().all()
        responses.append(
            TemplateResponse(
                template_id=template.template_id,
                child_id=template.child_id,
                created_at=template.created_at,
                updated_at=template.updated_at,
                items=[TemplateItemResponse.model_validate(i) for i in items],
            )
        )

    return responses


@router.get("/{template_id}", response_model=TemplateResponse)
@log_call(logger=api_logger)
async def get_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TemplateResponse:
    """获取模板详情"""
    result = await db.execute(
        select(TaskTemplate).where(TaskTemplate.template_id == template_id)
    )
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == template.child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    items_result = await db.execute(
        select(TemplateItem)
        .where(TemplateItem.template_id == template.template_id)
        .order_by(TemplateItem.sort_order)
    )
    items = items_result.scalars().all()

    return TemplateResponse(
        template_id=template.template_id,
        child_id=template.child_id,
        created_at=template.created_at,
        updated_at=template.updated_at,
        items=[TemplateItemResponse.model_validate(i) for i in items],
    )


@router.put("/{template_id}/items/{item_id}", response_model=TemplateItemResponse)
@log_call(logger=api_logger)
async def update_template_item(
    template_id: int,
    item_id: int,
    item_data: TemplateItemUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TemplateItemResponse:
    """更新模板项目"""
    result = await db.execute(
        select(TemplateItem).where(
            TemplateItem.item_id == item_id,
            TemplateItem.template_id == template_id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板项目不存在",
        )

    template_result = await db.execute(
        select(TaskTemplate).where(TaskTemplate.template_id == template_id)
    )
    template = template_result.scalar_one_or_none()

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == template.child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    update_data = item_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)

    template.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(item)
    return TemplateItemResponse.model_validate(item)


@router.delete("/{template_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
@log_call(logger=api_logger)
async def delete_template_item(
    template_id: int,
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """删除模板项目"""
    result = await db.execute(
        select(TemplateItem).where(
            TemplateItem.item_id == item_id,
            TemplateItem.template_id == template_id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板项目不存在",
        )

    template_result = await db.execute(
        select(TaskTemplate).where(TaskTemplate.template_id == template_id)
    )
    template = template_result.scalar_one_or_none()

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == template.child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    await db.delete(item)
    template.updated_at = datetime.now(timezone.utc)
    await db.commit()


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
@log_call(logger=api_logger)
async def delete_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """删除模板"""
    result = await db.execute(
        select(TaskTemplate).where(TaskTemplate.template_id == template_id)
    )
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    child_result = await db.execute(
        select(Child).where(
            Child.child_id == template.child_id,
            Child.user_id == current_user.user_id,
        )
    )
    if not child_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )

    await db.delete(template)
    await db.commit()
