"""
entry point for the consumer_only_api fastapi service
gets: http requests on port 8001
gives: health endpoints — data routes are added to router.py when ready
"""

from fastapi import FastAPI
from router import router

from consumer_only_api_config import ConsumerOnlyApiConfig
from connections import ConsumerOnlyApiConnections
from shared.logger import Logger
from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING

app = FastAPI(
    title="consumer_only_api",
    version="1.0.0"
)

# wiring — build config, connections, and logger once at startup
config = ConsumerOnlyApiConfig()

logger = Logger.get_logger(
    name="consumer-only-api",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = ConsumerOnlyApiConnections(config)
connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)

# attach config, connections, and logger to app state so routers can access them
app.state.config      = config
app.state.connections = connections
app.state.logger      = logger

app.include_router(router, prefix="/api", tags=["consumer-only-api"])


@app.get("/")
def root():
    return {"message": "consumer_only_api is running"}
