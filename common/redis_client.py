import redis
from common.config import REDIS_URL


def get_redis():
    return redis.Redis.from_url(
        REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5
    )


def check_redis():
    with get_redis() as client:
        return client.ping()