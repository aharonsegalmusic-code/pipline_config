"""
1_file_ingestor — reads wav files from the local filesystem and publishes them to kafka

gets: wav files from PODCAST_FOLDER on the filesystem
gives: one kafka event per file published to raw-files topic

flow:
    1. scans PODCAST_FOLDER for all .wav files
    2. for each file, extracts metadata using pathlib (name, size, path, timestamps)
    3. builds a json event with file path and metadata
    4. publishes the event to the raw-files kafka topic
    5. exits after all files are published (run-once service)
"""

from pathlib import Path

from shared.logger import Logger
from shared.kafka_publisher import KafkaPublisher

from ingestor_config import IngestorConfig
import logic


class IngestorOrchestrator:

    def __init__(self, kafka_publisher, config, logger):
        self.kafka_publisher = kafka_publisher
        self.config          = config
        self.logger          = logger

    def run(self):
        podcast_folder = Path(self.config.PODCAST_FOLDER)

        # --------------------------------------------------------
        # EXTRA: filter to only .wav files — implied by task
        # reason: folder may contain non-audio files
        # source: implied by task ("process wav podcast files")
        # --------------------------------------------------------
        wav_files = list(podcast_folder.glob("*.wav"))

        self.logger.info("found %s wav files in %s", len(wav_files), self.config.PODCAST_FOLDER)

        for file_path in wav_files:
            file_event = logic.build_file_event(file_path)
            self.kafka_publisher.publish(file_event)
            self.logger.info("published file event for %s", file_path.name)

        self.logger.info("all %s files published — ingestor done", len(wav_files))


# -----------------------------------------------------------------------
# wiring
# -----------------------------------------------------------------------

config = IngestorConfig()

logger = Logger.get_logger(
    name="file-ingestor",
    es_host=config.ES_HOST,
    log_index=config.LOG_INDEX
)

kafka_publisher = KafkaPublisher(config.KAFKA_BOOTSTRAP, config.KAFKA_TOPIC_OUT, logger)

orchestrator = IngestorOrchestrator(
    kafka_publisher=kafka_publisher,
    config=config,
    logger=logger
)
