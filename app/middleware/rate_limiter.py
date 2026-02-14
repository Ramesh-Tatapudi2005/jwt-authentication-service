from fastapi import Request
from datetime import datetime, timedelta
from collections import defaultdict


class RateLimiter:
    """Simple rate limiter for IP-based request throttling"""
    
    def __init__(self, requests_per_minute: int = 5):
        self.requests_per_minute = requests_per_minute
        self.requests = defaultdict(list)  # {ip: [timestamp1, timestamp2, ...]}
    
    def is_rate_limited(self, ip: str) -> tuple[bool, dict]:
        """
        Check if IP is rate limited.
        Returns: (is_limited, retry_info)
        """
        now = datetime.utcnow()
        window_start = now - timedelta(minutes=1)
        
        # Clean up old requests
        self.requests[ip] = [
            req_time for req_time in self.requests[ip]
            if req_time > window_start
        ]
        
        # Check if rate limited
        if len(self.requests[ip]) >= self.requests_per_minute:
            # Calculate retry-after
            oldest_request = self.requests[ip][0]
            retry_after = int((oldest_request + timedelta(minutes=1) - now).total_seconds()) + 1
            
            return True, {
                "retry_after": retry_after,
                "limit": self.requests_per_minute,
                "remaining": 0
            }
        
        # Record this request
        self.requests[ip].append(now)
        
        return False, {
            "retry_after": 0,
            "limit": self.requests_per_minute,
            "remaining": self.requests_per_minute - len(self.requests[ip])
        }


# Global rate limiters per endpoint
login_rate_limiter = RateLimiter(requests_per_minute=5)
