from unittest.mock import MagicMock, patch

from common.rate_limiter import check_rate_limit


@patch("common.rate_limiter.get_redis")
def test_first_ten_requests_allowed(mock_get_redis):
    redis_client = MagicMock()
    mock_get_redis.return_value.__enter__.return_value = redis_client

    redis_client.eval.side_effect = list(range(1, 11))

    for _ in range(10):
        assert check_rate_limit("192.168.1.10") is True


@patch("common.rate_limiter.get_redis")
def test_eleventh_request_blocked(mock_get_redis):
    redis_client = MagicMock()
    mock_get_redis.return_value.__enter__.return_value = redis_client

    redis_client.eval.return_value = 11

    assert check_rate_limit("192.168.1.10") is False


@patch("common.rate_limiter.get_redis")
def test_different_ip_gets_independent_counter(mock_get_redis):
    redis_client = MagicMock()
    mock_get_redis.return_value.__enter__.return_value = redis_client

    redis_client.eval.side_effect = [11, 1]

    assert check_rate_limit("192.168.1.10") is False
    assert check_rate_limit("192.168.1.20") is True

    assert redis_client.eval.call_args_list[0].args[2] == (
        "rate_limit:192.168.1.10"
    )

    assert redis_client.eval.call_args_list[1].args[2] == (
        "rate_limit:192.168.1.20"
    )