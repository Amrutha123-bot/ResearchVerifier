from common.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW
from common.redis_client import get_redis


RATE_LIMIT_SCRIPT = """
local count = redis.call("INCR", KEYS[1])

if count == 1 then
    redis.call("EXPIRE", KEYS[1], ARGV[1])
end

return count
"""


def check_rate_limit(client_ip: str) -> bool:
    """Return True if the client is within the rate limit."""

    key = f"rate_limit:{client_ip}"

    with get_redis() as redis_client:
        request_count = redis_client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            key,
            RATE_LIMIT_WINDOW,
        )

    return request_count <= RATE_LIMIT_REQUESTS