from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import threading
import time
from collections import deque

# --- Strategy Pattern: Base Interface ---
# --- Template Method Pattern: Defines the skeleton of the rate limiting process ---
class RateLimiter(ABC):
    def __init__(self):
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        """
        Template method:
        1. Acquire lock (Thread Safety)
        2. Execute specific algorithm logic (Hook)
        3. Log/Metrics (Optional)
        """
        with self.lock:
            current_time = time.time()
            allowed = self._is_allowed(client_id, current_time)
            
            # Simple Logging/Metrics as requested in doc.py
            status = "Allowed" if allowed else "Denied"
            print(f"[LOG] {self.__class__.__name__}: Request from {client_id} - {status}")
            
            return allowed

    @abstractmethod
    def _is_allowed(self, client_id: str, current_time: float) -> bool:
        """Hook method to be implemented by specific strategies."""
        pass


# --- Concrete Strategy: Fixed Window Algorithm ---
class FixedWindowRateLimiterStrategy(RateLimiter):
    def __init__(self, max_requests: int, window_size_in_sec: int):
        super().__init__()
        self.max_requests = max_requests
        self.window_size = window_size_in_sec
        self.client_counts: Dict[str, int] = {}
        self.window_starts: Dict[str, int] = {}

    def _is_allowed(self, client_id: str, current_time: float) -> bool:
        window_start = int(current_time) // self.window_size * self.window_size
        
        if client_id not in self.window_starts or self.window_starts[client_id] != window_start:
            self.window_starts[client_id] = window_start
            self.client_counts[client_id] = 0
        
        if self.client_counts[client_id] < self.max_requests:
            self.client_counts[client_id] += 1
            return True
        return False


# --- Concrete Strategy: Sliding Window Algorithm ---
class SlidingWindowRateLimiterStrategy(RateLimiter):
    def __init__(self, max_requests: int, window_size_in_sec: int):
        super().__init__()
        self.max_requests = max_requests
        self.window_size = window_size_in_sec
        self.client_timestamps: Dict[str, deque] = {}

    def _is_allowed(self, client_id: str, current_time: float) -> bool:
        if client_id not in self.client_timestamps:
            self.client_timestamps[client_id] = deque()
        
        timestamps = self.client_timestamps[client_id]

        # Remove timestamps outside the window
        while timestamps and (current_time - timestamps[0] > self.window_size):
            timestamps.popleft()
        
        if len(timestamps) < self.max_requests:
            timestamps.append(current_time)
            return True
        return False


# --- Factory Pattern: Encapsulates creation logic ---
class RateLimiterFactory:
    @staticmethod
    def create_rate_limiter(limiter_type: str, max_req: int, window_sec: int) -> RateLimiter:
        limiter_type = limiter_type.lower()
        if limiter_type == "fixed":
            return FixedWindowRateLimiterStrategy(max_req, window_sec)
        elif limiter_type == "sliding":
            return SlidingWindowRateLimiterStrategy(max_req, window_sec)
        else:
            raise ValueError(f"Unknown limiter type: {limiter_type}")


# --- Singleton Pattern: Consistent global state management ---
class RateLimiterManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:  # Fixed: used cls._lock instead of cls.lock
                if cls._instance is None:
                    cls._instance = super(RateLimiterManager, cls).__new__(cls)
                    cls._instance._limiter = None
        return cls._instance
    
    def set_strategy(self, limiter: RateLimiter): # Fixed: typo set_stragey -> set_strategy
        self._limiter = limiter

    def allow_request(self, client_id: str) -> bool:
        if self._limiter is None:
            # Handle gracefully or raise error
            print("[ERROR] No rate limiter strategy set.")
            return False
        return self._limiter.allow_request(client_id)


# --- Example Usage ---
if __name__ == "__main__":
    # Get the singleton manager
    manager = RateLimiterManager()
    client = "user_123"

    # 1. Test Fixed Window Strategy
    print("--- Testing Fixed Window (2 req / 5 sec) ---")
    fixed_limiter = RateLimiterFactory.create_rate_limiter("fixed", 2, 5)
    manager.set_strategy(fixed_limiter)

    for i in range(4):
        manager.allow_request(client)
        time.sleep(1)

    # 2. Test Sliding Window Strategy
    print("\n--- Testing Sliding Window (3 req / 60 sec) ---")
    sliding_limiter = RateLimiterFactory.create_rate_limiter("sliding", 3, 60)
    manager.set_strategy(sliding_limiter)
    
    for i in range(5):
        manager.allow_request(client)

    # Verify Singleton
    another_manager = RateLimiterManager()
    print(f"\nManager Instance IDs match: {id(manager) == id(another_manager)}")