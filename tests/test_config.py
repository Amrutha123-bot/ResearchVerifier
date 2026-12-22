
import os
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CACHE_SETTINGS = [
    ("VERDICT_CACHE_TTL", 86400),
    ("TAVILY_CACHE_TTL", 21600),
    ("OPENALEX_CACHE_TTL", 86400),
]

RATE_LIMIT_SETTINGS = [
    ("RATE_LIMIT_REQUESTS", 10),
    ("RATE_LIMIT_WINDOW", 60),
]

@pytest.mark.parametrize(("name", "expected"), CACHE_SETTINGS)
def test_cache_ttl_configuration(name, expected):
    env = os.environ.copy()
    env[name] = str(expected)

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            f"import common.config as config; "
            f"assert config.{name} == {expected}",
        ],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr

@pytest.mark.parametrize(("name", "expected"), RATE_LIMIT_SETTINGS)
def test_rate_limit_configuration(name, expected):
    env = os.environ.copy()
    env[name] = str(expected)

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            f"import common.config as config; "
            f"assert config.{name} == {expected}",
        ],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("name", "value"),
    [
        (name, value)
        for name, _ in CACHE_SETTINGS
        for value in ["0", "-10", "abc", "1.5"]
    ],
)
def test_invalid_cache_ttl(name, value):
    env = os.environ.copy()
    env[name] = value

    result = subprocess.run(
        [sys.executable, "-c", "import common.config"],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "RuntimeError" in result.stderr
    assert name in result.stderr

@pytest.mark.parametrize(
    ("name", "value"),
    [
        (name, value)
        for name, _ in RATE_LIMIT_SETTINGS
        for value in ["0", "-10", "abc", "1.5"]
    ],
)
def test_invalid_rate_limit_configuration(name, value):
    env = os.environ.copy()
    env[name] = value

    result = subprocess.run(
        [sys.executable, "-c", "import common.config"],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "RuntimeError" in result.stderr
    assert name in result.stderr