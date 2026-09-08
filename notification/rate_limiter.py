import time

from django_rq import get_connection


class TokenBucketRateLimiter:
    _LUA_ACQUIRE = """
    local key = KEYS[1]
    local capacity = tonumber(ARGV[1])
    local refill_rate = tonumber(ARGV[2])
    local now = tonumber(ARGV[3])
    local requested = tonumber(ARGV[4])

    local bucket = redis.call("HMGET", key, "tokens", "updated_at")
    local tokens = tonumber(bucket[1])
    local updated_at = tonumber(bucket[2])

    if tokens == nil then
        tokens = capacity
        updated_at = now
    end

    local elapsed = math.max(0, now - updated_at)
    tokens = math.min(capacity, tokens + elapsed * refill_rate)

    local allowed = 0
    if tokens >= requested then
        tokens = tokens - requested
        allowed = 1
    end

    redis.call("HMSET", key, "tokens", tokens, "updated_at", now)
    redis.call("EXPIRE", key, 3600)

    return {allowed, tostring(tokens)}
    """

    def __init__(self, name: str, capacity: int, refill_rate: float):
        self.key = f"token_bucket:{name}"
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.redis = get_connection()
        self._script = self.redis.register_script(self._LUA_ACQUIRE)

    def _try_acquire(self, tokens: int = 1) -> bool:
        now = time.time()
        allowed, _ = self._script(
            keys=[self.key],
            args=[self.capacity, self.refill_rate, now, tokens],
        )
        return bool(int(allowed))

    def acquire(self, tokens: int = 1, max_wait: float = 30.0) -> None:
        deadline = time.time() + max_wait

        while True:
            if self._try_acquire(tokens):
                return

            if time.time() >= deadline:
                raise TimeoutError(
                    f"Rate limit bucket '{self.key}' did not free up within {max_wait}s"
                )

            sleep_for = min(1.0 / self.refill_rate, deadline - time.time())
            time.sleep(max(sleep_for, 0.05))
