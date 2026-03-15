import os


class QueryApiConfig:

    def __init__(self):
        self.load()
        print(
            f"[5_query_api] config loaded — "
            f"ES_HOST:{self.ES_HOST}  "
            f"MONGO_URI:{self.MONGO_URI}  "
            f"API_PORT:{self.API_PORT}"
        )

    def load(self):
        self.ES_HOST         = os.getenv("ES_HOST",         "http://localhost:9200")
        self.ES_INDEX        = os.getenv("ES_INDEX",        "podcast-metadata")
        self.LOG_INDEX       = os.getenv("LOG_INDEX",       "system-logs")
        self.MONGO_URI       = os.getenv("MONGO_URI",       "mongodb://localhost:27017")
        self.MONGO_DB        = os.getenv("MONGO_DB",        "podcast-db")
        self.MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "podcast-files")
        self.API_PORT        = int(os.getenv("API_PORT",    "8000"))
