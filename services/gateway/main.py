from fastapi import FastAPI
from fastapi.responses import JSONResponse

from common.db import check_postgres
from common.redis_client import check_redis
from common.mq import check_rabbitmq
from common.qdrant_client import check_qdrant

app = FastAPI(
    title="Research Verifier API",
    description="Evidence-based research and claim verification system",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Research Verifier API",
        "version": "0.1.0"
    }


def check_service(check_function):
    try:
        return "healthy" if check_function() else "unhealthy"
    except Exception:
        return "unhealthy"


@app.get("/health")
def health():
    services = {
        "postgres": check_service(check_postgres),
        "redis": check_service(check_redis),
        "rabbitmq": check_service(check_rabbitmq),
        "qdrant": check_service(check_qdrant)
    }

    all_healthy = all(
        status == "healthy"
        for status in services.values()
    )

    return JSONResponse(
        status_code=200 if all_healthy else 503,
        content={
            "status": "ok" if all_healthy else "degraded",
            "service": "gateway",
            "dependencies": services
        }
    )