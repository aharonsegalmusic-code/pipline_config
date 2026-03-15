"""
orchestrator for the producer_only service — runs the main publish loop
gets: data from mongo, mysql, and elasticsearch
gives: kafka events published to topic_out on a fixed interval
"""

"""
flow:
    1. enters an infinite loop on a fixed poll interval
    2. reads records from mongo collection_1 via dal
    3. passes raw rows to logic.py for pandas-based processing
    4. publishes each processed row as a kafka event to topic_out
    5. logs every publish

components:
    kafka_publisher - KafkaPublisher from shared, publishes to topic_out
    mongo_col_1     - pymongo collection object for collection_1
    mongo_col_2     - pymongo collection object for collection_2
    mysql_client    - MySQLClient from shared, reads from table_1 and table_2
    es_client       - ElasticsearchClient from shared
    logger          - Logger from shared, writes to terminal and elasticsearch logs index
    config          - ProducerOnlyConfig, holds all env var values

strategy:
    - the producer reads from the databases and publishes — it does not modify any data
    - logic.py converts raw tuples to dicts via pandas before building the kafka event
    - poll interval is configurable via env var so it can be tuned without code changes
"""

import time

from shared.logger import Logger
from shared.kafka_publisher import KafkaPublisher

from producer_only_config import ProducerOnlyConfig
from connections import ProducerOnlyConnections
import dal
import logic

from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING


class ProducerOnlyOrchestrator:

    def __init__(self, kafka_publisher, mongo_col_1, mongo_col_2, mysql_client, es_client, redis_client, config, logger):
        self.kafka_publisher = kafka_publisher
        self.mongo_col_1     = mongo_col_1
        self.mongo_col_2     = mongo_col_2
        self.mysql_client    = mysql_client
        self.es_client       = es_client
        self.redis_client    = redis_client
        self.config          = config
        self.logger          = logger

    def publish_from_mongo(self):
        documents = dal.get_all_from_collection_1(self.mongo_col_1)
        dataframe = logic.to_dataframe(documents)
        rows = logic.from_dataframe(dataframe)
        for row in rows:
            event = logic.build_kafka_event(row)
            self.kafka_publisher.publish(event)
            self.logger.info("queued event for record_id: %s", event.get("record_id"))
        self.kafka_publisher.flush()

    def start(self):
        self.logger.info("producer_only started, publishing every %s seconds", self.config.POLL_INTERVAL_SECONDS)
        while True:
            try:
                self.publish_from_mongo()
            except Exception as error:
                self.logger.error("failed to publish batch: %s", error)
            time.sleep(self.config.POLL_INTERVAL_SECONDS)


# -----------------------------------------------------------------------
# wiring — creates all components and assembles the orchestrator
# -----------------------------------------------------------------------

config = ProducerOnlyConfig()

logger = Logger.get_logger(
    name="producer-only",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = ProducerOnlyConnections(config)

connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)

mongo_collection_1 = connections.mongo_client.collection("collection_1")
mongo_collection_2 = connections.mongo_client.collection("collection_2")

orchestrator = ProducerOnlyOrchestrator(
    kafka_publisher=KafkaPublisher(config.KAFKA_BOOTSTRAP, config.KAFKA_TOPIC_OUT, logger),
    mongo_col_1=mongo_collection_1,
    mongo_col_2=mongo_collection_2,
    mysql_client=connections.mysql_client,
    es_client=connections.es_client,
    redis_client=connections.redis_client,
    config=config,
    logger=logger
)
