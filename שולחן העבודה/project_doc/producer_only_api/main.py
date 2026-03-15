"""
entry point for the producer_only_api fastapi service
gets: http requests on port 8002
gives: health endpoints — publish routes are added to router.py when ready
"""

from fastapi import FastAPI
from router import router

from producer_only_api_config import ProducerOnlyApiConfig
from connections import ProducerOnlyApiConnections
from shared.logger import Logger
from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING

app = FastAPI(
    title="producer_only_api",
    version="1.0.0"
)

config = ProducerOnlyApiConfig()

logger = Logger.get_logger(
    name="producer-only-api",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = ProducerOnlyApiConnections(config)
connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)

app.state.config      = config
app.state.connections = connections
app.state.logger      = logger

app.include_router(router, prefix="/api", tags=["producer-only-api"])


@app.get("/")
def root():
    return {"message": "producer_only_api is running"}
