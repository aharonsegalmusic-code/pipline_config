"""
4_analyzer — classifies transcribed podcasts for bds and anti-israel content

gets: kafka events from transcribed-files topic (file_id + file_name)
gives: bds_percent, bds_is, and bds_threat_level added to the elasticsearch document

flow:
    1. consumes a kafka message from transcribed-files with the file_id
    2. fetches the transcription text from the elasticsearch document
    3. loads hostile and less-hostile word lists from the data folder
    4. scores the transcription — hostile words count double, less-hostile count once
    5. computes bds_percent, bds_is (threshold: 5%), and bds_threat_level (none/medium/high)
    6. updates the elasticsearch document with the analysis results
"""

from shared.logger import Logger
from shared.kafka_consumer import KafkaConsumerClient

from analyzer_config import AnalyzerConfig
from connections import AnalyzerConnections
import dal
import logic


class AnalyzerOrchestrator:

    def __init__(self, kafka_consumer, elasticsearch_client, word_lists, config, logger):
        self.kafka_consumer       = kafka_consumer
        self.elasticsearch_client = elasticsearch_client
        self.word_lists           = word_lists
        self.config               = config
        self.logger               = logger

    def process(self, kafka_message):
        file_id   = kafka_message["file_id"]
        file_name = kafka_message.get("file_name", file_id)

        transcription = dal.get_transcription_from_es(
            self.elasticsearch_client, self.config.ES_INDEX, file_id
        )
        self.logger.info("fetched transcription for %s — %s characters", file_name, len(transcription))

        bds_percent     = logic.score_transcription(transcription, self.word_lists)
        analysis_result = logic.build_analysis_result(bds_percent)

        dal.update_analysis_in_es(
            self.elasticsearch_client, self.config.ES_INDEX, file_id, analysis_result
        )
        self.logger.info(
            "analysis complete for %s — bds_percent: %s, threat: %s",
            file_name, bds_percent, analysis_result["bds_threat_level"]
        )

    def start(self):
        self.kafka_consumer.subscribe(self.config.KAFKA_TOPIC_IN)
        self.logger.info("4_analyzer started, waiting for messages...")
        while True:
            kafka_message = self.kafka_consumer.get_message()
            self.logger.info("received transcribed-file event for %s", kafka_message.get("file_name"))
            try:
                self.process(kafka_message)
            except Exception as error:
                self.logger.error("failed to analyze: %s", error)


# -----------------------------------------------------------------------
# wiring
# -----------------------------------------------------------------------

config = AnalyzerConfig()

logger = Logger.get_logger(
    name="analyzer",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

connections = AnalyzerConnections(config)

word_lists = logic.load_word_lists(config.WORD_LISTS_PATH)

orchestrator = AnalyzerOrchestrator(
    kafka_consumer=KafkaConsumerClient(config.KAFKA_BOOTSTRAP, config.KAFKA_GROUP_ID, logger),
    elasticsearch_client=connections.elasticsearch_client,
    word_lists=word_lists,
    config=config,
    logger=logger
)
