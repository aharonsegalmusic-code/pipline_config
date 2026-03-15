"""
connection test for elasticsearch
connects, indexes a test document, searches for it, then deletes it
run with: python connection_tests/test_elasticsearch.py
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shared.es_connection import ElasticsearchClient

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")

print("\n--- elasticsearch connection test ---\n")

try:
    es_client = ElasticsearchClient(ES_HOST)
    info = es_client.client.info()
    print("[OK]  connected to elasticsearch at", ES_HOST)
    print("      cluster name:", info["cluster_name"])

    test_index = "connection-test-temp"
    es_client.client.index(index=test_index, id="ping-001", document={
        "message": "hello from connection test",
        "status": "ok"
    })
    es_client.client.indices.refresh(index=test_index)
    print("[OK]  indexed test document")

    result = es_client.client.get(index=test_index, id="ping-001")
    print("[OK]  read back:", result["_source"])

    es_client.client.delete(index=test_index, id="ping-001")
    es_client.client.indices.delete(index=test_index, ignore_unavailable=True)
    print("[OK]  deleted test document and index")

    print("\n[PASS] elasticsearch is working correctly\n")

except Exception as error:
    print("[FAIL] elasticsearch error:", error)
    print("       make sure elasticsearch is running on port 9200")
