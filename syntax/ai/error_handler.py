#!/usr/bin/env python3

"""
Error Handling dan Retry Logic untuk Deepseek Chat API
Provides robust error recovery dengan exponential backoff
"""

import time
import logging
from typing import Callable, Any, Dict, Optional, TypeVar
from functools import wraps

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Type variables
F = TypeVar('F', bound=Callable[..., Any])


class DeepseekException(Exception):
    """Base exception untuk Deepseek errors"""
    pass


class RateLimitError(DeepseekException):
    """Raised ketika hit rate limit (429)"""
    pass


class AuthenticationError(DeepseekException):
    """Raised ketika authentication fails"""
    pass


class ServerError(DeepseekException):
    """Raised untuk server-side errors (5xx)"""
    pass


class TimeoutError(DeepseekException):
    """Raised ketika request timeout"""
    pass


class RetryConfig:
    """Configuration untuk retry behavior"""
    
    def __init__(
        self,
        max_retries: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        retry_on_timeout: bool = True,
        retry_on_rate_limit: bool = True,
        retry_on_server_error: bool = True
    ) -> None:
        """
        Initialize retry config
        
        Args:
            max_retries: Max number of retry attempts
            initial_delay: Initial delay in seconds (seconds)
            max_delay: Maximum delay between retries
            exponential_base: Multiplier untuk exponential backoff
            retry_on_timeout: Retry on timeout errors
            retry_on_rate_limit: Retry on rate limit (429)
            retry_on_server_error: Retry on server errors (5xx)
        """
        self.max_retries = max_retries
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.retry_on_timeout = retry_on_timeout
        self.retry_on_rate_limit = retry_on_rate_limit
        self.retry_on_server_error = retry_on_server_error


class ErrorHandler:
    """Handles errors dan retry logic untuk API calls"""
    
    def __init__(self, config: Optional[RetryConfig] = None) -> None:
        """Initialize error handler dengan retry config"""
        self.config = config or RetryConfig()
    
    def classify_error(self, error: Exception) -> str:
        """Classify error type untuk determine retry strategy"""
        error_str = str(error).lower()
        error_type = type(error).__name__
        
        # Check error messages
        if '429' in error_str or 'rate limit' in error_str:
            return 'rate_limit'
        
        if 'timeout' in error_str or 'timed out' in error_str:
            return 'timeout'
        
        if '5' in error_str and any(x in error_str for x in ['500', '502', '503', '504']):
            return 'server_error'
        
        if '401' in error_str or '403' in error_str or 'unauthorized' in error_str:
            return 'authentication'
        
        if 'connection' in error_str or 'network' in error_str:
            return 'network'
        
        return 'unknown'
    
    def should_retry(self, error: Exception) -> bool:
        """Determine jika error dapat di-retry"""
        error_type = self.classify_error(error)
        
        if error_type == 'rate_limit' and self.config.retry_on_rate_limit:
            return True
        
        if error_type == 'timeout' and self.config.retry_on_timeout:
            return True
        
        if error_type == 'server_error' and self.config.retry_on_server_error:
            return True
        
        if error_type == 'network':
            return True
        
        return False
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay sebelum retry dengan exponential backoff"""
        delay = self.config.initial_delay * (
            self.config.exponential_base ** attempt
        )
        
        # Add jitter untuk prevent thundering herd
        import random
        jitter = random.uniform(0, delay * 0.1)
        
        delay = min(delay + jitter, self.config.max_delay)
        return delay
    
    def execute_with_retry(
        self,
        func: Callable,
        *args: Any,
        **kwargs: Any
    ) -> Any:
        """Execute function dengan retry logic"""
        last_error = None
        
        for attempt in range(self.config.max_retries + 1):
            try:
                logger.info(f"Attempt {attempt + 1}/{self.config.max_retries + 1}")
                return func(*args, **kwargs)
            
            except Exception as error:
                last_error = error
                error_type = self.classify_error(error)
                
                if not self.should_retry(error):
                    logger.error(f"Non-retryable error: {error_type} - {error}")
                    raise
                
                if attempt >= self.config.max_retries:
                    logger.error(f"Max retries exceeded after {attempt + 1} attempts")
                    raise
                
                delay = self.calculate_delay(attempt)
                logger.warning(
                    f"Retry on {error_type} (attempt {attempt + 1}). "
                    f"Waiting {delay:.2f}s... Error: {error}"
                )
                
                time.sleep(delay)
        
        if last_error:
            raise last_error


def retry_on_error(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0
) -> Callable:
    """
    Decorator untuk add retry logic ke functions
    
    Usage:
        @retry_on_error(max_retries=3, initial_delay=1.0)
        def some_api_call():
            ...
    """
    
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            config = RetryConfig(
                max_retries=max_retries,
                initial_delay=initial_delay,
                max_delay=max_delay
            )
            
            handler = ErrorHandler(config)
            return handler.execute_with_retry(func, *args, **kwargs)
        
        return wrapper  # type: ignore
    
    return decorator


def parse_error_response(response: Dict[str, Any]) -> Optional[str]:
    """Parse error message dari API response"""
    if isinstance(response, dict):
        # Check berbagai error key formats
        for key in ['error', 'message', 'msg', 'error_message', 'description']:
            if key in response:
                return str(response[key])
        
        # Check nested error structure
        if 'data' in response and isinstance(response['data'], dict):
            return parse_error_response(response['data'])
    
    return None
