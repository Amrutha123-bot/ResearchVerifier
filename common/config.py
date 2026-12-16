import os
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]

load_dotenv(ROOT_DIR / ".env")

RUNNING_IN_DOCKER = Path("/.dockerenv").exists()


def service_url(name, docker_host):
    url = os.environ[name]

    if not RUNNING_IN_DOCKER:
        parts = urlsplit(url)

        if parts.hostname == docker_host:
            credentials, separator, host = parts.netloc.rpartition("@")

            new_host = "127.0.0.1"

            if parts.port:
                new_host += f":{parts.port}"

            new_netloc = credentials + separator + new_host

            url = urlunsplit(
                parts._replace(netloc=new_netloc)
            )

    return url


POSTGRES_URL = service_url("POSTGRES_URL", "postgres")
REDIS_URL = service_url("REDIS_URL", "redis")
RABBITMQ_URL = service_url("RABBITMQ_URL", "rabbitmq")
QDRANT_URL = service_url("QDRANT_URL", "qdrant")

raw_max = os.environ.get("MAX_CLAIMS_PER_SUBMISSION", "5")
try:
    MAX_CLAIMS_PER_SUBMISSION = int(raw_max)
except (ValueError, TypeError):
    raise RuntimeError(
        f"MAX_CLAIMS_PER_SUBMISSION must be a positive integer, got '{raw_max}'"
    )

if MAX_CLAIMS_PER_SUBMISSION < 1:
    raise RuntimeError(
        f"MAX_CLAIMS_PER_SUBMISSION must be a positive integer, got {MAX_CLAIMS_PER_SUBMISSION}"
    )