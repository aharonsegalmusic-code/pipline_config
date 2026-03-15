import os


class IngestorConfig:

    def __init__(self):
        self.load()
        print(
            f"[1_file_ingestor] config loaded — "
            f"PODCAST_FOLDER:{self.PODCAST_FOLDER}  "
            f"KAFKA_BOOTSTRAP:{self.KAFKA_BOOTSTRAP}  "
            f"KAFKA_TOPIC_OUT:{self.KAFKA_TOPIC_OUT}"
        )

    def load(self):
        self.KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
        self.KAFKA_TOPIC_OUT = os.getenv("KAFKA_TOPIC_OUT", "raw-files")
        self.ES_HOST         = os.getenv("ES_HOST",         "http://localhost:9200")
        self.LOG_INDEX       = os.getenv("LOG_INDEX",       "system-logs")
        self.PODCAST_FOLDER  = os.getenv("PODCAST_FOLDER",  "/data/podcasts")
