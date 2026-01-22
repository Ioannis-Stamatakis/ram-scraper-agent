import time
from functools import wraps
from typing import Callable
from ratelimit import limits, sleep_and_retry
from config.settings import settings


def rate_limited(calls: int = None, period: int = None) -> Callable:
    """
    Rate limiting decorator.

    Args:
        calls: Number of calls allowed in period (default from settings)
        period: Time period in seconds (default from settings)
    """
    calls = calls or settings.rate_limit_calls
    period = period or settings.rate_limit_period

    def decorator(func: Callable) -> Callable:
        @sleep_and_retry
        @limits(calls=calls, period=period)
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper
    return decorator


def add_random_delay(min_seconds: float = 2.0, max_seconds: float = 5.0) -> Callable:
    """
    Add random delay between requests to appear more human-like.

    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
    """
    import random

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = random.uniform(min_seconds, max_seconds)
            time.sleep(delay)
            return func(*args, **kwargs)
        return wrapper
    return decorator
