"""
runs all connection tests in sequence and prints a summary
run with: python connection_tests/test_all.py
"""

import os
import sys
import json
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from confluent_kafka import Producer, Consumer, TopicPartition, KafkaError
from shared.mongo_connection import Mongo
from shared.es_connection import ElasticsearchClient
from shared.mysql_connection import MySQLClient
from shared.redis_connection import RedisClient

MONGO_URI       = os.getenv("MONGO_URI",       "mongodb://127.0.0.1:27017/")
MONGO_DB        = os.getenv("MONGO_DB",        "test_mongo_db")
MYSQL_HOST      = os.getenv("MYSQL_HOST",      "127.0.0.1")
MYSQL_PORT      = int(os.getenv("MYSQL_PORT",  "3306"))
MYSQL_USER      = os.getenv("MYSQL_USER",      "root")
MYSQL_PASSWORD  = os.getenv("MYSQL_PASSWORD",  "root_pwd")
MYSQL_DATABASE  = os.getenv("MYSQL_DATABASE",  "test_db_sql")
ES_HOST         = os.getenv("ES_HOST",         "http://localhost:9200")
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
REDIS_HOST      = os.getenv("REDIS_HOST",      "localhost")
REDIS_PORT      = int(os.getenv("REDIS_PORT",  "6379"))

results = {}

print("\n========================================")
print("  running all connection tests")
print("========================================\n")

# --- mongo ---
try:
    mongo_client = Mongo(MONGO_URI, MONGO_DB)
    test_col = mongo_client.collection("connection_test_temp")
    test_col.insert_one({"_test_id": "all-ping"})
    test_col.delete_one({"_test_id": "all-ping"})
    mongo_client.close()
    results["mongo"] = "PASS"
    print("[OK]  mongo")
except Exception as error:
    results["mongo"] = f"FAIL — {error}"
    print("[FAIL] mongo —", error)

# --- mysql ---
try:
    mysql_client = MySQLClient(MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE)
    mysql_client.fetch_all("SELECT 1")
    mysql_client.close()
    results["mysql"] = "PASS"
    print("[OK]  mysql")
except Exception as error:
    results["mysql"] = f"FAIL — {error}"
    print("[FAIL] mysql —", error)

# --- elasticsearch ---
try:
    es_client = ElasticsearchClient(ES_HOST)
    es_client.client.info()
    results["elasticsearch"] = "PASS"
    print("[OK]  elasticsearch")
except Exception as error:
    results["elasticsearch"] = f"FAIL — {error}"
    print("[FAIL] elasticsearch —", error)

# --- kafka ---
try:
    producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP})
    test_msg = json.dumps({"test": "all-ping"}).encode("utf-8")
    producer.produce("connection-test-temp", test_msg)
    producer.flush()

    time.sleep(2)
    consumer = Consumer({
        "bootstrap.servers": KAFKA_BOOTSTRAP,
        "group.id": "all-test-group",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": "false"
    })
    consumer.assign([TopicPartition("connection-test-temp", 0, 0)])
    received = False
    deadline = time.time() + 10
    while time.time() < deadline:
        kafka_message = consumer.poll(2)
        if kafka_message and not kafka_message.error():
            received = True
            break
    consumer.close()

    if received:
        results["kafka"] = "PASS"
        print("[OK]  kafka")
    else:
        results["kafka"] = "FAIL — no message received in 10 seconds"
        print("[FAIL] kafka — no message received")

except Exception as error:
    results["kafka"] = f"FAIL — {error}"
    print("[FAIL] kafka —", error)

# --- redis ---
try:
    redis_client = RedisClient(REDIS_HOST, REDIS_PORT)
    redis_client.client.ping()
    redis_client.close()
    results["redis"] = "PASS"
    print("[OK]  redis")
except Exception as error:
    results["redis"] = f"FAIL — {error}"
    print("[FAIL] redis —", error)

# --- summary ---
print("\n========================================")
print("  summary")
print("========================================")
for service, result in results.items():
    print(f"  {service:<20} {result}")
print()
