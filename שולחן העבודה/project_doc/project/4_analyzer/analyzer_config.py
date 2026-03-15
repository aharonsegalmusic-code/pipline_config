import os


class AnalyzerConfig:

    def __init__(self):
        self.load()
        print(
            f"[4_analyzer] config loaded — "
            f"KAFKA_BOOTSTRAP:{self.KAFKA_BOOTSTRAP}  "
            f"ES_HOST:{self.ES_HOST}"
        )

    def load(self):
        self.KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
        self.KAFKA_TOPIC_IN  = os.getenv("KAFKA_TOPIC_IN",  "transcribed-files")
        self.KAFKA_GROUP_ID  = os.getenv("KAFKA_GROUP_ID",  "analyzer-group")
        self.ES_HOST         = os.getenv("ES_HOST",         "http://localhost:9200")
        self.ES_INDEX        = os.getenv("ES_INDEX",        "podcast-metadata")
        self.LOG_INDEX       = os.getenv("LOG_INDEX",       "system-logs")
        self.WORD_LISTS_PATH = os.getenv("WORD_LISTS_PATH", "/data/word_lists.json")
