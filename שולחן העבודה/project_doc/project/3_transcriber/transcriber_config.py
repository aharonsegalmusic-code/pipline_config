import os


class TranscriberConfig:

    def __init__(self):
        self.load()
        print(
            f"[3_transcriber] config loaded — "
            f"KAFKA_BOOTSTRAP:{self.KAFKA_BOOTSTRAP}  "
            f"MONGO_URI:{self.MONGO_URI}  "
            f"ES_HOST:{self.ES_HOST}"
        )

    def load(self):
        self.KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
        self.KAFKA_TOPIC_IN  = os.getenv("KAFKA_TOPIC_IN",  "stored-files")
        self.KAFKA_TOPIC_OUT = os.getenv("KAFKA_TOPIC_OUT", "transcribed-files")
        self.KAFKA_GROUP_ID  = os.getenv("KAFKA_GROUP_ID",  "transcriber-group")
        self.MONGO_URI       = os.getenv("MONGO_URI",       "mongodb://127.0.0.1:27017/")
        self.MONGO_DB        = os.getenv("MONGO_DB",        "podcast_db")
        self.ES_HOST         = os.getenv("ES_HOST",         "http://localhost:9200")
        self.ES_INDEX        = os.getenv("ES_INDEX",        "podcast-metadata")
        self.LOG_INDEX       = os.getenv("LOG_INDEX",       "system-logs")
