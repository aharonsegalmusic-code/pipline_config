"""
api routes for the producer_consumer_api service
gets: http requests
gives: health status responses — consume and publish routes are added here when ready
"""

from fastapi import APIRouter, Request
from models import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(request: Request):
    connections = request.app.state.connections
    config = request.app.state.config
    logger = request.app.state.logger

    mongo_status   = "unknown"
    mysql_status   = "unknown"
    elastic_status = "unknown"
    redis_status   = "unknown"

    try:
        connections.mongo_client.client.admin.command("ping")
        mongo_status = "ok"
    except Exception as error:
        mongo_status = f"error: {error}"
        logger.error("health check mongo failed: %s", error)

    try:
        connections.mysql_client.fetch_all("SELECT 1")
        mysql_status = "ok"
    except Exception as error:
        mysql_status = f"error: {error}"
        logger.error("health check mysql failed: %s", error)

    try:
        connections.es_client.client.info()
        elastic_status = "ok"
    except Exception as error:
        elastic_status = f"error: {error}"
        logger.error("health check elasticsearch failed: %s", error)

    try:
        connections.redis_client.client.ping()
        redis_status = "ok"
    except Exception as error:
        redis_status = f"error: {error}"
        logger.error("health check redis failed: %s", error)

    logger.info("health check completed — mongo: %s, mysql: %s, elastic: %s, redis: %s",
                mongo_status, mysql_status, elastic_status, redis_status)

    return HealthResponse(
        status="healthy",
        service="producer_consumer_api",
        mongo=mongo_status,
        mysql=mysql_status,
        elastic=elastic_status,
        redis=redis_status
    )
