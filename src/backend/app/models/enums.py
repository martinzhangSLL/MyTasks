"""
枚举类型定义

定义系统中使用的枚举类型
"""
from enum import Enum


class CompletionStatus(str, Enum):
    """任务完成状态"""

    PENDING = "pending"
    COMPLETED = "completed"
    INCOMPLETE = "incomplete"
    PARTIAL = "partial"
    SKIPPED = "skipped"


class ScoreType(str, Enum):
    """分值类型"""

    REWARD = "reward"
    PENALTY = "penalty"


class Gender(str, Enum):
    """性别"""

    MALE = "male"
    FEMALE = "female"


class UserRole(str, Enum):
    """用户角色"""

    PARENT = "parent"
    ADMIN = "admin"
