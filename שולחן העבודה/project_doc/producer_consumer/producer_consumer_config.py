"""
loads environment variables for the producer_consumer service
gets: env vars or local default values
gives: config attributes used during wiring in the orchestrator
"""

import os


class ProducerConsumerConfig:

    def __init__(self):
        self.load()
        print(
            f"[producer_consumer] config loaded — "
            f"KAFKA_BOOTSTRAP:{self.KAFKA_BOOTSTRAP}  "
            f"MONGO_URI:{self.MONGO_URI}  "
            f"MYSQL_HOST:{self.MYSQL_HOST}  "
            f"ES_HOST:{self.ES_HOST}  "
            f"REDIS_HOST:{self.REDIS_HOST}"
        )

    def load(self):
        self.KAFKA_BOOTSTRAP  = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
        self.KAFKA_TOPIC_IN   = os.getenv("KAFKA_PC_TOPIC_IN", "topic_pc_in")
        self.KAFKA_TOPIC_OUT  = os.getenv("KAFKA_PC_TOPIC_OUT", "topic_pc_out")
        self.KAFKA_GROUP_ID   = os.getenv("KAFKA_PC_GROUP_ID", "producer_consumer_group")

        self.MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
        self.MONGO_DB  = os.getenv("MONGO_DB", "test_mongo_db")

        self.MYSQL_HOST     = os.getenv("MYSQL_HOST", "127.0.0.1")
        self.MYSQL_PORT     = int(os.getenv("MYSQL_PORT", "3306"))
        self.MYSQL_USER     = os.getenv("MYSQL_USER", "root")
        self.MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root_pwd")
        self.MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "test_db_sql")

        self.ES_HOST    = os.getenv("ES_HOST", "http://localhost:9200")
        self.ES_INDEX_1 = os.getenv("ES_INDEX_1", "test_index_1")
        self.ES_INDEX_2 = os.getenv("ES_INDEX_2", "test_index_2")
        self.LOG_INDEX  = os.getenv("LOG_INDEX", "system-logs")

        self.REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
        self.REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

