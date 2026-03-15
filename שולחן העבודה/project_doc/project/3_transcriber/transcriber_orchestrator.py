"""
3_transcriber — converts wav audio to text and stores the transcription in elasticsearch

gets: kafka events from stored-files topic (file_id + file_name)
gives: transcription text added to the elasticsearch document, signal to transcribed-files topic

flow:
    1. consumes a kafka message from stored-files with the file_id
    2. fetches the raw wav bytes from mongodb using the file_id
    3. writes bytes to a temporary wav file
    4. runs speech-to-text using speech_recognition with google api
    5. updates the elasticsearch document with the transcription field
    6. publishes the file_id to transcribed-files topic to trigger analysis
"""

from shared.logger import Logger
from shared.kafka_consumer import KafkaConsumerClient
from shared.kafka_publisher import KafkaPublisher

from transcriber_config import TranscriberConfig
from connections import TranscriberConnections
import dal
import logic


class TranscriberOrchestrator:

    def __init__(self, kafka_consumer, kafka_publisher, mongo_collection,
                 elasticsearch_client, config, logger):
        self.kafka_consumer       = kafka_consumer
        self.kafka_publisher      = kafka_publisher
        self.mongo_collection     = mongo_collection
        self.elasticsearch_client = elasticsearch_client
        self.config               = config
        self.logger               = logger

    def process(self, kafka_message):
        file_id   = kafka_message["file_id"]
        file_name = kafka_message.get("file_name", file_id)

        mongo_document = dal.get_file_from_mongo(self.mongo_collection, file_id)
        file_bytes = mongo_document["file_content"]
        self.logger.info("fetched file bytes from mongo — file_id: %s", file_id)

        transcription = logic.transcribe_audio(file_bytes)
        self.logger.info("transcribed %s — %s characters", file_name, len(transcription))

        dal.update_transcription_in_es(self.elasticsearch_client, self.config.ES_INDEX, file_id, transcription)
        self.logger.info("updated transcription in elasticsearch — file_id: %s", file_id)

        self.kafka_publisher.publish({"file_id": file_id, "file_name": file_name})
        self.logger.info("published to transcribed-files — file_id: %s", file_id)

    def start(self):
        self.kafka_consumer.subscribe(self.config.KAFKA_TOPIC_IN)
        self.logger.info("3_transcriber started, waiting for messages...")
        while True:
            kafka_message = self.kafka_consumer.get_message()
            self.logger.info("received stored-file event for %s", kafka_message.get("file_name"))
            try:
                self.process(kafka_message)
            except Exception as error:
                self.logger.error("failed to transcribe: %s", error)


# -----------------------------------------------------------------------
# wiring
# -----------------------------------------------------------------------

config = TranscriberConfig()

logger = Logger.get_logger(
    name="transcriber",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = TranscriberConnections(config)

mongo_collection = connections.mongo_client.collection("podcast-files")

orchestrator = TranscriberOrchestrator(
    kafka_consumer=KafkaConsumerClient(config.KAFKA_BOOTSTRAP, config.KAFKA_GROUP_ID, logger),
    kafka_publisher=KafkaPublisher(config.KAFKA_BOOTSTRAP, config.KAFKA_TOPIC_OUT, logger),
    mongo_collection=mongo_collection,
    elasticsearch_client=connections.elasticsearch_client,
    config=config,
    logger=logger
)
