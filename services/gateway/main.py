import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from redis.exceptions import RedisError

from common.database import init_db
from common.db import check_postgres
from common.redis_client import check_redis
from common.rate_limiter import check_rate_limit
from common.mq import check_rabbitmq
from common.qdrant_client import check_qdrant
from common.outbox import dispatch_one
from common.config import ENABLE_KAFKA
from common.kafka_outbox import dispatch_one as dispatch_kafka_one
from common.kafka import close_kafka_producer

from services.gateway.routers.submissions import router as submissions_router
from services.gateway.routers.claims import router as claims_router
from services.gateway.routers.documents import router as documents_router
from services.gateway.routers.feedback import router as feedback_router

logger = logging.getLogger(__name__)


async def outbox_dispatch_loop():
    while True:
        try:
            dispatched = await run_in_threadpool(dispatch_one)

            if not dispatched:
                await asyncio.sleep(1)

        except asyncio.CancelledError:
            raise

        except Exception:
            logger.exception(
                "Unexpected error in outbox dispatcher. Retrying in 1 second."
            )
            await asyncio.sleep(1)


async def kafka_outbox_dispatch_loop():
    while True:
        dispatch_task = asyncio.create_task(
            run_in_threadpool(dispatch_kafka_one)
        )

        try:
            dispatched = await asyncio.shield(dispatch_task)

            if not dispatched:
                await asyncio.sleep(1)

        except asyncio.CancelledError:
            try:
                await asyncio.shield(dispatch_task)
            except Exception:
                logger.exception(
                    "Kafka outbox dispatch failed during shutdown."
                )
            raise

        except Exception:
            logger.exception(
                "Unexpected error in Kafka outbox dispatcher. Retrying in 1 second."
            )
            await asyncio.sleep(1)


def create_app(
    db_initializer=init_db,
    enable_outbox_dispatcher=True,
    enable_kafka_dispatcher=ENABLE_KAFKA,
):

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        db_initializer()

        dispatcher_task = None
        kafka_dispatcher_task = None

        if enable_outbox_dispatcher:
            dispatcher_task = asyncio.create_task(
                outbox_dispatch_loop(),
                name="outbox-dispatcher",
            )

        if enable_kafka_dispatcher:
            kafka_dispatcher_task = asyncio.create_task(
                kafka_outbox_dispatch_loop(),
                name="kafka-outbox-dispatcher",
            )

        try:
            yield
        finally:
            if dispatcher_task is not None:
                dispatcher_task.cancel()
                with suppress(asyncio.CancelledError):
                    await dispatcher_task

            if kafka_dispatcher_task is not None:
                kafka_dispatcher_task.cancel()
                with suppress(asyncio.CancelledError):
                    await kafka_dispatcher_task
                await run_in_threadpool(close_kafka_producer)

    app = FastAPI(
        title="Research Verifier API",
        description="Evidence-based research and claim verification system",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.include_router(submissions_router)
    app.include_router(claims_router)
    app.include_router(documents_router)
    app.include_router(feedback_router)

    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        path = request.url.path

        protected = (
            path == "/claims"
            or path.startswith("/claims/")
            or path == "/submissions"
            or path.startswith("/submissions/")
        )

        if protected:
            client_ip = request.client.host if request.client else "unknown"

            try:
                allowed = await run_in_threadpool(
                    check_rate_limit, client_ip
                )
            except RedisError:
                return JSONResponse(
                    status_code=503,
                    content={"detail": "Rate limiter unavailable"},
                )

            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Too many requests"},
                )

        return await call_next(request)

    @app.get("/")
    def root():
        return {
            "message": "Welcome to Research Verifier API",
            "version": "0.1.0",
        }

    @app.get("/health")
    def health():
        services = {
            "postgres": check_service(check_postgres),
            "redis": check_service(check_redis),
            "rabbitmq": check_service(check_rabbitmq),
            "qdrant": check_service(check_qdrant),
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
                "dependencies": services,
            },
        )

    return app


def check_service(check_function):
    try:
        return "healthy" if check_function() else "unhealthy"
    except Exception:
        return "unhealthy"


app = create_app()
