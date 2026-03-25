"""
Pydantic 模式模块

用于请求验证和响应序列化
"""
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
)
from app.schemas.child import (
    ChildCreate,
    ChildUpdate,
    ChildResponse,
    ChildListResponse,
)
from app.schemas.template import (
    TemplateItemCreate,
    TemplateItemUpdate,
    TemplateItemResponse,
    TemplateCreate,
    TemplateResponse,
)
from app.schemas.daily_task import (
    DailyTaskResponse,
    DailyTaskListResponse,
    DailyTaskSummary,
    TaskRecordCreate,
    TaskRecordUpdate,
    TaskRecordResponse,
    OptionalTaskCreate,
)
from app.schemas.statistics import (
    DailyStatResponse,
    WeeklyStatResponse,
    WeeklyStatDetail,
    HistoryStatResponse,
)

__all__ = [
    # User
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "Token",
    "TokenData",
    # Child
    "ChildCreate",
    "ChildUpdate",
    "ChildResponse",
    "ChildListResponse",
    # Template
    "TemplateItemCreate",
    "TemplateItemUpdate",
    "TemplateItemResponse",
    "TemplateCreate",
    "TemplateResponse",
    # DailyTask
    "DailyTaskResponse",
    "DailyTaskListResponse",
    "DailyTaskSummary",
    "TaskRecordCreate",
    "TaskRecordUpdate",
    "TaskRecordResponse",
    "OptionalTaskCreate",
    # Statistics
    "DailyStatResponse",
    "WeeklyStatResponse",
    "WeeklyStatDetail",
    "HistoryStatResponse",
]
