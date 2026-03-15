"""
orchestrator for the producer_consumer service — consume, process, republish loop
gets: kafka messages from topic_pc_in
gives: processed events published to topic_pc_out, data written to mongo, mysql, elasticsearch
"""

"""
flow:
    1. subscribes the kafka consumer to topic_pc_in
    2. enters an infinite loop calling get_message() which blocks until a message arrives
    3. passes the raw message to logic.process_message() for pandas-based processing
    4. writes the processed data to mongo, mysql, and elasticsearch via dal
    5. builds an output event and publishes it to topic_pc_out

components:
    kafka_consumer  - KafkaConsumerClient from shared, polls topic_pc_in
    kafka_publisher - KafkaPublisher from shared, publishes to topic_pc_out
    mongo_col_1     - pymongo collection object for collection_1
    mongo_col_2     - pymongo collection object for collection_2
    mysql_client    - MySQLClient from shared
    es_client       - ElasticsearchClient from shared
    logger          - Logger from shared, writes to terminal and elasticsearch logs index
    config          - ProducerConsumerConfig, holds all env var values

strategy:
    - the service reads from one topic, enriches data, saves to databases, then publishes to another
    - this is the classic consumer-transform-produce pipeline pattern
    - logic.py handles all data transformation so the orchestrator stays clean
"""

from shared.logger import Logger
from shared.kafka_consumer import KafkaConsumerClient
from shared.kafka_publisher import KafkaPublisher

from producer_consumer_config import ProducerConsumerConfig
from connections import ProducerConsumerConnections
import dal
import logic

from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING


class ProducerConsumerOrchestrator:

    def __init__(self, kafka_consumer, kafka_publisher, mongo_col_1, mongo_col_2,
                 mysql_client, es_client, redis_client, config, logger):
        self.kafka_consumer  = kafka_consumer
        self.kafka_publisher = kafka_publisher
        self.mongo_col_1     = mongo_col_1
        self.mongo_col_2     = mongo_col_2
        self.mysql_client    = mysql_client
        self.es_client       = es_client
        self.redis_client    = redis_client
        self.config          = config
        self.logger          = logger

    def process(self, raw_message):
        processed_data = logic.process_message(raw_message)

        doc_1 = logic.build_collection_1_doc(processed_data)
        dal.insert_to_collection_1(self.mongo_col_1, doc_1)
        self.logger.info("inserted to mongo collection_1: %s", doc_1.get("record_id"))

        dal.index_to_es(self.es_client, self.config.ES_INDEX_1, doc_1["record_id"], doc_1)
        self.logger.info("indexed to elasticsearch %s", self.config.ES_INDEX_1)

        output_event = logic.build_output_event(processed_data)
        self.kafka_publisher.publish(output_event)
        self.kafka_publisher.flush()
        self.logger.info("published processed event for record_id: %s", output_event.get("record_id"))

    def start(self):
        self.kafka_consumer.subscribe(self.config.KAFKA_TOPIC_IN)
        self.logger.info("producer_consumer started, waiting for messages...")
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

config = ProducerConsumerConfig()

logger = Logger.get_logger(
    name="producer-consumer",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = ProducerConsumerConnections(config)

connections.es_client.setup_index(config.ES_INDEX_1, INDEX_1_MAPPING)
connections.es_client.setup_index(config.ES_INDEX_2, INDEX_2_MAPPING)

mongo_collection_1 = connections.mongo_client.collection("collection_1")
mongo_collection_2 = connections.mongo_client.collection("collection_2")

orchestrator = ProducerConsumerOrchestrator(
    kafka_consumer=KafkaConsumerClient(config.KAFKA_BOOTSTRAP, config.KAFKA_GROUP_ID, logger),
    kafka_publisher=KafkaPublisher(config.KAFKA_BOOTSTRAP, config.KAFKA_TOPIC_OUT, logger),
    mongo_col_1=mongo_collection_1,
    mongo_col_2=mongo_collection_2,
    mysql_client=connections.mysql_client,
    es_client=connections.es_client,
    redis_client=connections.redis_client,
    config=config,
    logger=logger
)
