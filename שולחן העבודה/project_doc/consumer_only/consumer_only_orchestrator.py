"""
orchestrator for the consumer_only service — runs the main loop
gets: kafka messages from topic_in
gives: processed data written to mongo collection_1/2, mysql table_1/2, and elasticsearch
"""

"""
flow:
    1. subscribes the kafka consumer to the input topic
    2. enters an infinite loop calling get_message() which blocks until a message arrives
    3. passes the raw message dict to logic.process_message() for pandas-based processing
    4. dal functions write the result to mongo, mysql, and elasticsearch

components:
    kafka_consumer  - KafkaConsumerClient from shared, polls topic_in
    mongo_col_1     - pymongo collection object for collection_1
    mongo_col_2     - pymongo collection object for collection_2
    mysql_client    - MySQLClient from shared, writes to table_1 and table_2
    es_client       - ElasticsearchClient from shared, indexes to test_index_1
    logger          - Logger from shared, writes to terminal and elasticsearch logs index
    config          - ConsumerOnlyConfig, holds all env var values

strategy:
    - all connections are created once in the wiring section below and passed into the class
    - logic.py is kept separate so data transformations can be changed without touching this file
    - dal.py is kept separate so all sql and mongo queries are in one place
"""

from shared.logger import Logger
from shared.kafka_consumer import KafkaConsumerClient

from consumer_only_config import ConsumerOnlyConfig
from connections import ConsumerOnlyConnections
import dal
import logic

from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING


class ConsumerOnlyOrchestrator:

    def __init__(self, kafka_consumer, mongo_col_1, mongo_col_2, mysql_client, es_client, redis_client, config, logger):
        self.kafka_consumer = kafka_consumer
        self.mongo_col_1    = mongo_col_1
        self.mongo_col_2    = mongo_col_2
        self.mysql_client   = mysql_client
        self.es_client      = es_client
        self.redis_client   = redis_client
        self.config         = config
        self.logger         = logger

    def process(self, raw_message):
        processed_data = logic.process_message(raw_message)

        doc_1 = logic.build_collection_1_doc(processed_data)
        dal.insert_to_collection_1(self.mongo_col_1, doc_1)
        self.logger.info("inserted to mongo collection_1: %s", doc_1.get("record_id"))

        doc_2 = logic.build_collection_2_doc(processed_data)
        dal.insert_to_collection_2(self.mongo_col_2, doc_2)
        self.logger.info("inserted to mongo collection_2: %s", doc_2.get("record_id"))

        dal.insert_into_table_1(
            self.mysql_client,
            doc_1["record_id"], doc_1["name"], doc_1["email"],
            doc_1["status"], doc_1["score"], doc_1["is_active"], doc_1["created_at"]
        )
        self.logger.info("inserted to mysql table_1")

        dal.index_to_es(self.es_client, self.config.ES_INDEX_1, doc_1["record_id"], doc_1)
        self.logger.info("indexed to elasticsearch %s", self.config.ES_INDEX_1)

    def start(self):
        self.kafka_consumer.subscribe(self.config.KAFKA_TOPIC_IN)
        self.logger.info("consumer_only started, waiting for messages...")
        while True:
            raw_message = self.kafka_consumer.get_message()
            self.logger.info("received message from kafka")
            try:
                self.process(raw_message)
            except Exception as error:
                self.logger.error("failed to process message: %s", error)


# -----------------------------------------------------------------------
# wiring — creates all components and assembles the orchestrator
# -----------------------------------------------------------------------

config = ConsumerOnlyConfig()

logger = Logger.get_logger(
    name="consumer-only",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = ConsumerOnlyConnections(config)

# set up elasticsearch indexes before the loop starts
connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)

mongo_collection_1 = connections.mongo_client.collection("collection_1")
mongo_collection_2 = connections.mongo_client.collection("collection_2")

orchestrator = ConsumerOnlyOrchestrator(
    kafka_consumer=KafkaConsumerClient(config.KAFKA_BOOTSTRAP, config.KAFKA_GROUP_ID, logger),
    mongo_col_1=mongo_collection_1,
    mongo_col_2=mongo_collection_2,
    mysql_client=connections.mysql_client,
    es_client=connections.es_client,
    redis_client=connections.redis_client,
    config=config,
    logger=logger
)
