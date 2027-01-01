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
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

KAFKA_BOOTSTRAP_SERVERS = os.environ.get(
    "KAFKA_BOOTSTRAP", "kafka:29092"
)
ENABLE_KAFKA = os.environ.get("ENABLE_KAFKA", "false").lower() == "true"

KAFKA_SECURITY_PROTOCOL = os.getenv(
    "KAFKA_SECURITY_PROTOCOL", "PLAINTEXT"
)
if KAFKA_SECURITY_PROTOCOL not in {"PLAINTEXT", "SASL_SSL"}:
    raise ValueError("Unsupported Kafka security protocol")
KAFKA_CLIENT_CONFIG = {
    "security_protocol": KAFKA_SECURITY_PROTOCOL,
}

if KAFKA_SECURITY_PROTOCOL == "SASL_SSL":
    KAFKA_CLIENT_CONFIG.update({
        "sasl_mechanism": "PLAIN",
        "sasl_plain_username": os.environ["KAFKA_SASL_USERNAME"],
        "sasl_plain_password": os.environ["KAFKA_SASL_PASSWORD"],
    })


def positive_int_setting(name, default):
    raw_value = os.environ.get(name, str(default))

    try:
        value = int(raw_value)
    except (ValueError, TypeError):
        raise RuntimeError(
            f"{name} must be a positive integer, got '{raw_value}'"
        )

    if value < 1:
        raise RuntimeError(
            f"{name} must be a positive integer, got {value}"
        )

    return value


VERDICT_CACHE_TTL = positive_int_setting(
    "VERDICT_CACHE_TTL", 86400
)

TAVILY_CACHE_TTL = positive_int_setting(
    "TAVILY_CACHE_TTL", 21600
)

OPENALEX_CACHE_TTL = positive_int_setting(
    "OPENALEX_CACHE_TTL", 86400
)
MAX_ACADEMIC_SEARCHES = positive_int_setting(
    "MAX_ACADEMIC_SEARCHES", 2
)

# API rate limiting
RATE_LIMIT_REQUESTS = positive_int_setting("RATE_LIMIT_REQUESTS", 10)
RATE_LIMIT_WINDOW = positive_int_setting("RATE_LIMIT_WINDOW", 60)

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