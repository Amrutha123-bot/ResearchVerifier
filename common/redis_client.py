import redis
from common.config import REDIS_URL


# Shared connection pool per application process
redis_pool = redis.ConnectionPool.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5,
    max_connections=50,
)


def get_redis():
    return redis.Redis(connection_pool=redis_pool)


def check_redis():
    with get_redis() as client:
        return client.ping()