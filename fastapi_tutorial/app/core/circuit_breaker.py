import asyncio
from typing import Callable, Any
from enum import Enum
import time

class CircuitBreakerOpenException(Exception):
    """Raised when the circuit breaker is open and the request is rejected immediately"""
    pass

class CircuitBreakerStates(Enum):
    CLOSE = "CLOSE"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 30):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.state = CircuitBreakerStates.CLOSE
        self.last_state_change = time.time()

    def _to_state(self, new_state: str):
        """
            Helper to transition states and track timestamps.
            Reque
        """      
        print(f"🔌 Circuit Breaker state change: {self.state} ➡️ {new_state}")
        self.state = new_state
        self.last_state_change = time.time()
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        now = time.time()

        # 1. Handle OPEN State
        if self.state == CircuitBreakerStates.OPEN:
            # If the recovery timeout has passed, move to HALF_OPEN to test the service

            if now - self.last_state_change > self.recovery_timeout:
                self._to_state(CircuitBreakerStates.HALF_OPEN)
            else:
                # Fail Fast
                raise CircuitBreakerOpenException("Circuit breaker is open, cannot serve request")
        
        # 2. Execute the third-party call
        try:
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)

            # If successful and we were HALF-OPEN, close the circuit again!
            if self.state == CircuitBreakerStates.HALF_OPEN:
                self.failure_count = 0
                self._to_state(CircuitBreakerStates.CLOSE)
            
            return result
        except Exception as e:
            # 3. Handle Failure
            self.failure_count += 1
            print(f"❌ External call failed. Failures: {self.failure_count}/{self.failure_threshold}")

            if self.state in (CircuitBreakerStates.CLOSE, CircuitBreakerStates.HALF_OPEN) and self.failure_count >= self.failure_threshold:
                self._to_state(CircuitBreakerStates.OPEN)
            
            raise e