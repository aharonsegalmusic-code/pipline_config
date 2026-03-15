"""
root test file — verifies connections for all six services in one run
checks that every service can reach mongo, mysql, and elasticsearch using its own config
run with: python tests/test_all_services.py
"""

import sys
import os

# add project root to path so service configs and shared modules can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.mongo_connection import Mongo
from shared.es_connection import ElasticsearchClient
from shared.mysql_connection import MySQLClient
from shared.redis_connection import RedisClient

from consumer_only.consumer_only_config import ConsumerOnlyConfig
from producer_only.producer_only_config import ProducerOnlyConfig
from producer_consumer.producer_consumer_config import ProducerConsumerConfig
from consumer_only_api.consumer_only_api_config import ConsumerOnlyApiConfig
from producer_only_api.producer_only_api_config import ProducerOnlyApiConfig
from producer_consumer_api.producer_consumer_api_config import ProducerConsumerApiConfig

all_configs = {
    "consumer_only":         ConsumerOnlyConfig(),
    "producer_only":         ProducerOnlyConfig(),
    "producer_consumer":     ProducerConsumerConfig(),
    "consumer_only_api":     ConsumerOnlyApiConfig(),
    "producer_only_api":     ProducerOnlyApiConfig(),
    "producer_consumer_api": ProducerConsumerApiConfig(),
}

results = {}

print("\n========================================")
print("  all-services connection test")
print("========================================\n")

for service_name, config in all_configs.items():
    print(f"--- {service_name} ---")
    service_results = {}

    # mongo
    try:
        mongo_client = Mongo(config.MONGO_URI, config.MONGO_DB)
        mongo_client.client.admin.command("ping")
        mongo_client.close()
        service_results["mongo"] = "ok"
        print("  [OK]  mongo")
    except Exception as error:
        service_results["mongo"] = f"fail: {error}"
        print("  [FAIL] mongo —", error)

    # mysql
    try:
        mysql_client = MySQLClient(
            config.MYSQL_HOST, config.MYSQL_PORT,
            config.MYSQL_USER, config.MYSQL_PASSWORD,
            config.MYSQL_DATABASE
        )
        mysql_client.fetch_all("SELECT 1")
        mysql_client.close()
        service_results["mysql"] = "ok"
        print("  [OK]  mysql")
    except Exception as error:
        service_results["mysql"] = f"fail: {error}"
        print("  [FAIL] mysql —", error)

    # elasticsearch
    try:
        es_client = ElasticsearchClient(config.ES_HOST)
        es_client.client.info()
        service_results["elastic"] = "ok"
        print("  [OK]  elasticsearch")
    except Exception as error:
        service_results["elastic"] = f"fail: {error}"
        print("  [FAIL] elasticsearch —", error)

    # redis
    try:
        redis_client = RedisClient(config.REDIS_HOST, config.REDIS_PORT)
        redis_client.client.ping()
        redis_client.close()
        service_results["redis"] = "ok"
        print("  [OK]  redis")
    except Exception as error:
        service_results["redis"] = f"fail: {error}"
        print("  [FAIL] redis —", error)

    results[service_name] = service_results
    print()

# --- final summary ---
print("========================================")
print("  summary")
print("========================================")
for service_name, checks in results.items():
    mongo_status   = checks.get("mongo",   "?")
    mysql_status   = checks.get("mysql",   "?")
    elastic_status = checks.get("elastic", "?")
    redis_status   = checks.get("redis",   "?")
    print(f"  {service_name:<26} mongo={mongo_status}  mysql={mysql_status}  elastic={elastic_status}  redis={redis_status}")
print()
