"""
entry point for the producer_consumer_api fastapi service
gets: http requests on port 8003
gives: health endpoints — consume and publish routes are added to router.py when ready
"""

from fastapi import FastAPI
from router import router

from producer_consumer_api_config import ProducerConsumerApiConfig
from connections import ProducerConsumerApiConnections
from shared.logger import Logger
from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING

app = FastAPI(
    title="producer_consumer_api",
    version="1.0.0"
)

config = ProducerConsumerApiConfig()

logger = Logger.get_logger(
    name="producer-consumer-api",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = ProducerConsumerApiConnections(config)
connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)

app.state.config      = config
app.state.connections = connections
app.state.logger      = logger

app.include_router(router, prefix="/api", tags=["producer-consumer-api"])


@app.get("/")
def root():
    return {"message": "producer_consumer_api is running"}
