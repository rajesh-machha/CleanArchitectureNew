import time
from typing import Dict, Tuple

class SlidingWindowRateLimiter:
    def __init__(self, limit: int, window_sec: int):
        self.limit = limit
        self.window = window_sec
        self._hits: Dict[str, list[float]] = {}

    def allow(self, key: str) -> Tuple[bool, int]:
        now = time.time()
        bucket = self._hits.setdefault(key, [])
        cutoff = now - self.window
        while bucket and bucket[0] < cutoff:
            bucket.pop(0)
        if len(bucket) < self.limit:
            bucket.append(now)
            remaining = self.limit - len(bucket)
            return True, remaining
        return False, 0
