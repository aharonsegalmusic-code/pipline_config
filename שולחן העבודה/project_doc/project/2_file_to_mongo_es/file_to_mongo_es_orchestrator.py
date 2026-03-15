"""
2_file_to_mongo_es — stores file content in mongo and metadata in elasticsearch

gets: kafka events from raw-files topic (file path + metadata)
gives: file bytes stored in mongo, metadata indexed in elasticsearch, signal to stored-files topic

flow:
    1. consumes a kafka message from raw-files containing file path and metadata
    2. computes a unique file_id using md5 hash of the file path
    3. reads the raw wav bytes from disk using the file path in the message
    4. stores the bytes in mongodb under the podcast-files collection
    5. indexes the file metadata in elasticsearch under podcast-metadata index
    6. publishes the file_id to the stored-files kafka topic to trigger transcription
"""

from shared.logger import Logger
from shared.kafka_consumer import KafkaConsumerClient
from shared.kafka_publisher import KafkaPublisher
from shared.es_index_config import PODCAST_METADATA_MAPPING

from file_to_mongo_es_config import FileToMongoEsConfig
from connections import FileToMongoEsConnections
import dal
import logic


class FileToMongoEsOrchestrator:

    def __init__(self, kafka_consumer, kafka_publisher, mongo_collection,
                 elasticsearch_client, config, logger):
        self.kafka_consumer       = kafka_consumer
        self.kafka_publisher      = kafka_publisher
        self.mongo_collection     = mongo_collection
        self.elasticsearch_client = elasticsearch_client
        self.config               = config
        self.logger               = logger

    def process(self, kafka_message):
        file_path = kafka_message["file_path"]
        file_id   = logic.compute_file_id(file_path)

        with open(file_path, "rb") as file_handle:
            file_bytes = file_handle.read()

        mongo_document = logic.build_mongo_document(file_id, kafka_message["file_name"], file_bytes)
        dal.store_file_in_mongo(self.mongo_collection, mongo_document)
        self.logger.info("stored file in mongo — file_id: %s", file_id)

        es_metadata = logic.build_es_metadata(file_id, kafka_message)
        dal.index_metadata_in_es(self.elasticsearch_client, self.config.ES_INDEX, file_id, es_metadata)
        self.logger.info("indexed metadata in elasticsearch — file_id: %s", file_id)

        self.kafka_publisher.publish({"file_id": file_id, "file_name": kafka_message["file_name"]})
        self.logger.info("published to stored-files — file_id: %s", file_id)

    def start(self):
        self.kafka_consumer.subscribe(self.config.KAFKA_TOPIC_IN)
        self.logger.info("2_file_to_mongo_es started, waiting for messages...")
        while True:
            kafka_message = self.kafka_consumer.get_message()
            self.logger.info("received file event for %s", kafka_message.get("file_name"))
            try:
                self.process(kafka_message)
            except Exception as error:
                self.logger.error("failed to process message: %s", error)


# -----------------------------------------------------------------------
# wiring
# -----------------------------------------------------------------------

config = FileToMongoEsConfig()

logger = Logger.get_logger(
    name="file-to-mongo-es",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = FileToMongoEsConnections(config)
connections.elasticsearch_client.setup_index(config.ES_INDEX, PODCAST_METADATA_MAPPING)

mongo_collection = connections.mongo_client.collection("podcast-files")

orchestrator = FileToMongoEsOrchestrator(
    kafka_consumer=KafkaConsumerClient(config.KAFKA_BOOTSTRAP, config.KAFKA_GROUP_ID, logger),
    kafka_publisher=KafkaPublisher(config.KAFKA_BOOTSTRAP, config.KAFKA_TOPIC_OUT, logger),
    mongo_collection=mongo_collection,
    elasticsearch_client=connections.elasticsearch_client,
    config=config,
    logger=logger
)
