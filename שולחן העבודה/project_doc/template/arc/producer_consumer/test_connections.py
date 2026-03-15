"""
connection tests for the producer_consumer service
tests that mongo, mysql, and elasticsearch are reachable using this service's config
run with: python producer_consumer/test_connections.py
"""

from producer_consumer_config import ProducerConsumerConfig
from shared.mongo_connection import Mongo
from shared.es_connection import ElasticsearchClient
from shared.mysql_connection import MySQLClient
from shared.redis_connection import RedisClient

config = ProducerConsumerConfig()

print("\n--- producer_consumer connection tests ---\n")

# --- mongo ---
try:
    mongo_client = Mongo(config.MONGO_URI, config.MONGO_DB)
    mongo_client.client.admin.command("ping")
    print("[OK]  mongo connected —", config.MONGO_URI)
    mongo_client.close()
except Exception as error:
    print("[FAIL] mongo —", error)
    print("       make sure mongo is running on port 27017")

# --- mysql ---
try:
    mysql_client = MySQLClient(
        config.MYSQL_HOST, config.MYSQL_PORT,
        config.MYSQL_USER, config.MYSQL_PASSWORD,
        config.MYSQL_DATABASE
    )
    mysql_client.fetch_all("SELECT 1")
    print("[OK]  mysql connected —", config.MYSQL_HOST, config.MYSQL_DATABASE)
    mysql_client.close()
except Exception as error:
    print("[FAIL] mysql —", error)
    print("       make sure mysql is running on port 3306 and test_db_sql exists")

# --- elasticsearch ---
try:
    es_client = ElasticsearchClient(config.ES_HOST)
    es_client.client.info()
    print("[OK]  elasticsearch connected —", config.ES_HOST)
except Exception as error:
    print("[FAIL] elasticsearch —", error)
    print("       make sure elasticsearch is running on port 9200")

# --- redis ---
try:
    redis_client = RedisClient(config.REDIS_HOST, config.REDIS_PORT)
    redis_client.client.ping()
    print("[OK]  redis connected —", config.REDIS_HOST, config.REDIS_PORT)
    redis_client.close()
except Exception as error:
    print("[FAIL] redis —", error)
    print("       make sure redis is running on port 6379")

print()
