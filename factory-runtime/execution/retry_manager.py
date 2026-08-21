import asyncio
from enum import Enum
from typing import Optional, List, Type

class RetryPolicy(str, Enum):
    NONE = "NONE"
    FIXED = "FIXED"
    EXPONENTIAL_BACKOFF = "EXPONENTIAL_BACKOFF"

class RetryManager:
    def __init__(
        self,
        policy: RetryPolicy = RetryPolicy.EXPONENTIAL_BACKOFF,
        max_retries: int = 3,
        base_delay: float = 1.0,
        backoff_factor: float = 1.5,
        retryable_exceptions: Optional[List[Type[Exception]]] = None
    ):
        self.policy = policy
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.backoff_factor = backoff_factor
        self.retryable_exceptions = retryable_exceptions or [Exception]

    def should_retry(self, current_attempt: int, exception: Optional[Exception] = None) -> bool:
        if self.policy == RetryPolicy.NONE:
            return False

        if current_attempt >= self.max_retries:
            return False

        if exception is not None and self.retryable_exceptions:
            # Check if exception is instance of any retryable type
            if not any(isinstance(exception, exc_type) for exc_type in self.retryable_exceptions):
                return False

        return True

    def calculate_delay(self, current_attempt: int) -> float:
        if self.policy == RetryPolicy.NONE:
            return 0.0
        elif self.policy == RetryPolicy.FIXED:
            return self.base_delay
        elif self.policy == RetryPolicy.EXPONENTIAL_BACKOFF:
            return self.base_delay * (self.backoff_factor ** current_attempt)
        return self.base_delay

    async def wait_before_retry(self, current_attempt: int) -> float:
        delay = self.calculate_delay(current_attempt)
        if delay > 0:
            await asyncio.sleep(delay)
        return delay
