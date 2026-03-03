"""
Rate Limiting Service
---------------------
Provides intelligent rate limiting for agent creation and execution
to prevent "too many requests" errors.
"""

import time
import logging
from typing import Dict, Optional
from collections import defaultdict, deque
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)


class RateLimitService:
    """Service to manage rate limiting for agent operations"""
    
    def __init__(self):
        # Rate limiting configuration
        self.limits = {
            'agent_creation': {
                'max_requests': 5,      # 5 requests per minute
                'window_seconds': 60
            },
            'agent_execution': {
                'max_requests': 10,     # 10 requests per minute
                'window_seconds': 60
            },
            'template_clone': {
                'max_requests': 3,       # 3 requests per minute
                'window_seconds': 60
            }
        }
        
        # Store request history per user
        self.request_history: Dict[str, Dict[str, deque]] = defaultdict(
            lambda: defaultdict(deque)
        )
    
    def check_rate_limit(self, user_id: str, operation: str) -> bool:
        """
        Check if user has exceeded rate limit for operation
        
        Args:
            user_id: User identifier
            operation: Operation type ('agent_creation', 'agent_execution', etc.)
            
        Returns:
            True if request is allowed, False if rate limited
        """
        if operation not in self.limits:
            return True  # No limit configured
            
        limit_config = self.limits[operation]
        current_time = time.time()
        
        # Clean old requests outside the window
        window_start = current_time - limit_config['window_seconds']
        history = self.request_history[user_id][operation]
        
        # Remove expired requests
        while history and history[0] < window_start:
            history.popleft()
        
        # Check if within limit
        if len(history) >= limit_config['max_requests']:
            return False
            
        # Record this request
        history.append(current_time)
        return True
    
    def get_retry_after(self, user_id: str, operation: str) -> int:
        """
        Calculate seconds until next allowed request
        
        Args:
            user_id: User identifier
            operation: Operation type
            
        Returns:
            Seconds to wait before next request
        """
        if operation not in self.limits:
            return 0
            
        limit_config = self.limits[operation]
        history = self.request_history[user_id][operation]
        
        if len(history) < limit_config['max_requests']:
            return 0
            
        # Next allowed time is when oldest request expires
        oldest_request = history[0]
        next_allowed = oldest_request + limit_config['window_seconds']
        return max(0, int(next_allowed - time.time()))
    
    def raise_rate_limit_exception(self, user_id: str, operation: str):
        """Raise appropriate HTTP exception for rate limiting"""
        retry_after = self.get_retry_after(user_id, operation)
        
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            headers={"Retry-After": str(retry_after)},
            detail={
                "error": "rate_limit_exceeded",
                "message": f"Too many {operation} requests. Please try again in {retry_after} seconds.",
                "retry_after": retry_after,
                "operation": operation
            }
        )
    
    def wrap_with_rate_limit(self, operation: str, max_concurrent: int = 3):
        """
        Decorator to add rate limiting to functions
        
        Args:
            operation: Operation type for rate limiting
            max_concurrent: Maximum concurrent executions (for execution operations)
        """
        def decorator(func):
            async def wrapper(*args, **kwargs):
                # Extract user_id from kwargs or args
                user_id = kwargs.get('user_id') or kwargs.get('current_user', {}).get('user_id')
                
                if not user_id:
                    # If no user_id available, skip rate limiting
                    return await func(*args, **kwargs)
                
                # Check rate limit
                if not self.check_rate_limit(user_id, operation):
                    self.raise_rate_limit_exception(user_id, operation)
                
                # For execution operations, also check concurrent limit
                if operation == 'agent_execution':
                    if not self._check_concurrent_limit(user_id, max_concurrent):
                        raise HTTPException(
                            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                            detail="Too many concurrent executions. Please wait for others to complete."
                        )
                
                return await func(*args, **kwargs)
            return wrapper
        return decorator
    
    def _check_concurrent_limit(self, user_id: str, max_concurrent: int) -> bool:
        """Check concurrent execution limit (simplified implementation)"""
        # This would need to track active executions in a real implementation
        # For now, we'll allow it to pass through
        return True
    
    def get_user_stats(self, user_id: str) -> Dict[str, Dict[str, int]]:
        """Get current rate limit stats for user"""
        stats = {}
        current_time = time.time()
        
        for operation, limit_config in self.limits.items():
            history = self.request_history[user_id][operation]
            window_start = current_time - limit_config['window_seconds']
            
            # Count recent requests
            recent_requests = sum(1 for timestamp in history if timestamp >= window_start)
            
            stats[operation] = {
                'current_requests': recent_requests,
                'max_requests': limit_config['max_requests'],
                'window_seconds': limit_config['window_seconds'],
                'remaining': max(0, limit_config['max_requests'] - recent_requests)
            }
        
        return stats


# Singleton instance
rate_limit_service = RateLimitService()