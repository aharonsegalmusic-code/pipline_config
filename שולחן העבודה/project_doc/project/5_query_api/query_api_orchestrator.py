"""
5_query_api — http api for querying podcast analysis results

gets: http requests from clients
gives: podcast metadata and analysis results from elasticsearch, audio bytes from mongodb

routes:
    GET /files                      — all files metadata from elasticsearch
    GET /files/{file_id}            — single file metadata by id
    GET /files/bds                  — all files flagged as bds content
    GET /files/threat/{threat_level} — files filtered by threat level (none/medium/high)
    GET /audio/{file_id}            — raw wav bytes from mongodb
"""

import uvicorn
from fastapi import FastAPI

from shared.logger import Logger
from query_api_config import QueryApiConfig
from connections import QueryApiConnections
from router import router


class QueryApiOrchestrator:

    def __init__(self, elasticsearch_client, mongo_collection, config, logger):
        self.elasticsearch_client = elasticsearch_client
        self.mongo_collection     = mongo_collection
        self.config               = config
        self.logger               = logger

        self.app = FastAPI(title="5_query_api")
        self.app.state.elasticsearch_client = elasticsearch_client
        self.app.state.mongo_collection     = mongo_collection
        self.app.state.config               = config
        self.app.state.logger               = logger
        self.app.include_router(router)

    def start(self):
        self.logger.info("5_query_api starting on port %s", self.config.API_PORT)
        uvicorn.run(self.app, host="0.0.0.0", port=self.config.API_PORT)


# -----------------------------------------------------------------------
# wiring
# -----------------------------------------------------------------------

config = QueryApiConfig()

logger = Logger.get_logger(
    name="query-api",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = QueryApiConnections(config)

mongo_collection = connections.mongo_client.collection(config.MONGO_COLLECTION)

orchestrator = QueryApiOrchestrator(
    elasticsearch_client=connections.elasticsearch_client,
    mongo_collection=mongo_collection,
    config=config,
    logger=logger
)
