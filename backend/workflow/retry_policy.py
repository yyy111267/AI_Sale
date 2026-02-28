"""重试策略 - 处理工作流步骤失败重试"""
from typing import Optional, Callable
from enum import Enum
import time


class RetryStrategy(str, Enum):
    """重试策略"""
    FIXED = "fixed"  # 固定延迟
    EXPONENTIAL = "exponential"  # 指数退避
    LINEAR = "linear"  # 线性增长


class RetryPolicy:
    """重试策略管理器"""
    
    def __init__(
        self,
        max_retries: int = 3,
        strategy: RetryStrategy = RetryStrategy.EXPONENTIAL,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        backoff_factor: float = 2.0
    ):
        """
        初始化重试策略
        
        Args:
            max_retries: 最大重试次数
            strategy: 重试策略
            initial_delay: 初始延迟（秒）
            max_delay: 最大延迟（秒）
            backoff_factor: 退避因子
        """
        self.max_retries = max_retries
        self.strategy = strategy
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
    
    def calculate_delay(self, retry_count: int) -> float:
        """
        计算重试延迟
        
        Args:
            retry_count: 当前重试次数
            
        Returns:
            延迟时间（秒）
        """
        if self.strategy == RetryStrategy.FIXED:
            return self.initial_delay
        
        elif self.strategy == RetryStrategy.LINEAR:
            delay = self.initial_delay * (retry_count + 1)
        
        elif self.strategy == RetryStrategy.EXPONENTIAL:
            delay = self.initial_delay * (self.backoff_factor ** retry_count)
        
        else:
            delay = self.initial_delay
        
        return min(delay, self.max_delay)
    
    def should_retry(self, retry_count: int, error: Exception) -> bool:
        """
        判断是否应该重试
        
        Args:
            retry_count: 当前重试次数
            error: 异常对象
            
        Returns:
            是否应该重试
        """
        # 超过最大重试次数
        if retry_count >= self.max_retries:
            return False
        
        # 可以根据异常类型判断是否重试
        # 例如：网络错误可重试，参数错误不重试
        non_retryable_errors = (ValueError, TypeError, KeyError)
        if isinstance(error, non_retryable_errors):
            return False
        
        return True
    
    def execute_with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> any:
        """
        执行函数，失败时自动重试
        
        Args:
            func: 要执行的函数
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数返回值
            
        Raises:
            最后一次执行的异常
        """
        retry_count = 0
        last_error = None
        
        while retry_count <= self.max_retries:
            try:
                return func(*args, **kwargs)
            
            except Exception as e:
                last_error = e
                
                if not self.should_retry(retry_count, e):
                    raise
                
                retry_count += 1
                
                if retry_count <= self.max_retries:
                    delay = self.calculate_delay(retry_count - 1)
                    print(f"⚠️  执行失败，{delay:.1f}秒后重试 ({retry_count}/{self.max_retries})")
                    time.sleep(delay)
        
        # 所有重试都失败
        if last_error:
            raise last_error


# 预定义的重试策略
DEFAULT_RETRY_POLICY = RetryPolicy(
    max_retries=3,
    strategy=RetryStrategy.EXPONENTIAL,
    initial_delay=1.0
)

AGGRESSIVE_RETRY_POLICY = RetryPolicy(
    max_retries=5,
    strategy=RetryStrategy.EXPONENTIAL,
    initial_delay=0.5
)

CONSERVATIVE_RETRY_POLICY = RetryPolicy(
    max_retries=2,
    strategy=RetryStrategy.FIXED,
    initial_delay=2.0
)
