from collections import deque
from collections import defaultdict
class RateLimiter:
    def __init__(self, limit: int, window_seconds: int):
        if not isinstance(limit, int) or not isinstance(window_seconds, int):
            raise ValueError

        if limit <= 0 or window_seconds <= 0:
            raise ValueError

        self.limit = limit
        self.window_seconds = window_seconds

        self.requests: dict[str, deque[int]] = defaultdict(deque)
        self.timestamps: dict[str, list[int]] = defaultdict(int)

    def allow(self, user_id: str, timestamp: int) -> bool:

        if not isinstance(user_id, str) or not isinstance(timestamp, int) or user_id == "" or timestamp < 0:
            raise ValueError

        if user_id not in self.requests:
            self.requests[user_id] = deque()
            self.timestamps[user_id] = []

        self.timestamps[user_id].append(timestamp)

        while self.requests[user_id] and self.requests[user_id][0] <= timestamp - self.window_seconds:
            self.requests[user_id].popleft()

        if len(self.requests[user_id]) < self.limit:
            self.requests[user_id].append(timestamp)
            return True

        return False


