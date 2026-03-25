"""
日志装饰器

提供 @log_call 装饰器，自动记录方法的入参、出参和异常
"""
import functools
import inspect
import logging
import traceback
from typing import Callable, Any

from app.logging_config import api_logger, service_logger


def log_call(logger: logging.Logger = None, include_args: bool = True, include_result: bool = True):
    """
    方法日志装饰器

    Args:
        logger: 日志记录器，默认使用 api_logger
        include_args: 是否记录入参
        include_result: 是否记录出参

    Usage:
        @log_call()  # 使用默认 logger
        @log_call(logger=service_logger)
        @log_call(include_args=False)  # 不记录入参
        @log_call(include_result=False)  # 不记录出参
    """
    if logger is None:
        logger = api_logger

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            method_name = func.__qualname__
            # 过滤敏感参数
            safe_kwargs = _filter_sensitive_kwargs(kwargs)

            logger.debug(f"▶ [{method_name}] 开始")
            if include_args and (args or kwargs):
                logger.debug(f"   入参: args={args[1:] if args else ()}, kwargs={safe_kwargs}")

            try:
                result = await func(*args, **kwargs)
                if include_result:
                    logger.debug(f"   出参: {result}")
                logger.debug(f"◀ [{method_name}] 结束")
                return result
            except Exception as e:
                logger.error(f"✗ [{method_name}] 异常: {type(e).__name__}: {e}")
                logger.debug(f"   堆栈: {traceback.format_exc()}")
                raise

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            method_name = func.__qualname__
            safe_kwargs = _filter_sensitive_kwargs(kwargs)

            logger.debug(f"▶ [{method_name}] 开始")
            if include_args and (args or kwargs):
                logger.debug(f"   入参: args={args[1:] if args else ()}, kwargs={safe_kwargs}")

            try:
                result = func(*args, **kwargs)
                if include_result:
                    logger.debug(f"   出参: {result}")
                logger.debug(f"◀ [{method_name}] 结束")
                return result
            except Exception as e:
                logger.error(f"✗ [{method_name}] 异常: {type(e).__name__}: {e}")
                logger.debug(f"   堆栈: {traceback.format_exc()}")
                raise

        # 根据函数类型返回对应的包装器
        if asyncio_iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


def logCalculation(logger: logging.Logger = None):
    """
    重要计算日志装饰器

    Usage:
        @logCalculation()
        def calculate_score():
            pass
    """
    if logger is None:
        logger = service_logger

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            method_name = func.__qualname__
            logger.info(f"⚡ [{method_name}] 计算开始 | args={args}, kwargs={kwargs}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"⚡ [{method_name}] 计算完成 | result={result}")
                return result
            except Exception as e:
                logger.error(f"⚡ [{method_name}] 计算异常: {e}")
                raise

        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            method_name = func.__qualname__
            logger.info(f"⚡ [{method_name}] 计算开始 | args={args}, kwargs={kwargs}")
            try:
                result = await func(*args, **kwargs)
                logger.info(f"⚡ [{method_name}] 计算完成 | result={result}")
                return result
            except Exception as e:
                logger.error(f"⚡ [{method_name}] 计算异常: {e}")
                raise

        if asyncio_iscoroutinefunction(func):
            return async_wrapper
        return wrapper

    return decorator


def _filter_sensitive_kwargs(kwargs: dict) -> dict:
    """过滤敏感参数"""
    sensitive_keys = {"password", "token", "secret", "authorization", "password_hash"}
    filtered = {}
    for k, v in kwargs.items():
        if k.lower() in sensitive_keys:
            filtered[k] = "***"
        else:
            filtered[k] = v
    return filtered


def asyncio_iscoroutinefunction(func) -> bool:
    """检查是否为异步函数"""
    return inspect.iscoroutinefunction(func)


# 便捷的日志记录函数
def log_entry_point(logger: logging.Logger = None):
    """入口日志装饰器"""
    if logger is None:
        logger = api_logger

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            logger.info(f"🚀 [{func.__name__}] 请求进入")
            return await func(*args, **kwargs)

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            logger.info(f"🚀 [{func.__name__}] 请求进入")
            return func(*args, **kwargs)

        if asyncio_iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator
