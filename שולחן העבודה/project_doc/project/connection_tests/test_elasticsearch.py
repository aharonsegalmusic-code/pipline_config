"""
test_elasticsearch.py — verifies that elasticsearch is reachable and working

what it does:
    1. connects to elasticsearch
    2. indexes a test document
    3. retrieves it by id
    4. deletes it
"""

import os
from elasticsearch import Elasticsearch

ES_HOST    = os.getenv("ES_HOST", "http://localhost:9200")
TEST_INDEX = "connection-test-index"
TEST_DOC   = {"message": "elasticsearch connection ok", "status": "test"}
TEST_ID    = "test-doc-1"

print(f"connecting to elasticsearch at {ES_HOST}...")

try:
    elasticsearch_client = Elasticsearch(ES_HOST)

    if not elasticsearch_client.ping():
        raise ConnectionError("ping failed")
    print("  ping successful")

    elasticsearch_client.index(index=TEST_INDEX, id=TEST_ID, document=TEST_DOC)
    elasticsearch_client.indices.refresh(index=TEST_INDEX)
    print("  document indexed")

    result  = elasticsearch_client.get(index=TEST_INDEX, id=TEST_ID)
    fetched = result["_source"]

    if fetched.get("message") == TEST_DOC["message"]:
        print("  document retrieved successfully")
        print("[PASS] elasticsearch connection ok")
    else:
        print(f"  unexpected document: {fetched}")
        print("[FAIL] elasticsearch document mismatch")

    elasticsearch_client.delete(index=TEST_INDEX, id=TEST_ID)
    elasticsearch_client.indices.delete(index=TEST_INDEX, ignore_unavailable=True)
    print("  test data cleaned up")

except Exception as error:
    print(f"[FAIL] elasticsearch connection failed: {error}")
    print("  make sure elasticsearch is running on port 9200")
    print(f"  current value: {ES_HOST}")
