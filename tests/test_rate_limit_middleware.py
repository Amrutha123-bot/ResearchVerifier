
from redis.exceptions import RedisError


def test_allowed_request_continues_to_api(client, monkeypatch):
    monkeypatch.setattr(
        "services.gateway.main.check_rate_limit",
        lambda client_ip: True,
    )

    response = client.get("/claims/not-a-valid-uuid")

    # The request reaches the claims endpoint.
    # Invalid UUID should produce validation error 422.
    assert response.status_code == 422

def test_rate_limited_request_returns_429(client, monkeypatch):
    monkeypatch.setattr(
        "services.gateway.main.check_rate_limit",
        lambda client_ip: False,
    )

    response = client.post("/claims")

    assert response.status_code == 429
    assert response.json() == {
        "detail": "Too many requests"
    }


def test_redis_failure_returns_503(client, monkeypatch):
    def simulate_redis_failure(client_ip):
        raise RedisError("Redis unavailable")

    monkeypatch.setattr(
        "services.gateway.main.check_rate_limit",
        simulate_redis_failure,
    )

    response = client.post("/claims")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Rate limiter unavailable"
    }
