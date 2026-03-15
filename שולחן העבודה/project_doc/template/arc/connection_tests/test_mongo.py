"""
connection test for mongodb
connects, inserts a test document, reads it back, then deletes it
run with: python connection_tests/test_mongo.py
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shared.mongo_connection import Mongo

MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
MONGO_DB  = os.getenv("MONGO_DB", "test_mongo_db")

print("\n--- mongo connection test ---\n")

mongo_client = Mongo(MONGO_URI, MONGO_DB)
test_collection = mongo_client.collection("_connection_test")

test_doc = {"_test_id": "mongo-ping", "value": "hello from connection test"}

try:
    test_collection.insert_one(test_doc)
    print("[OK]  inserted test document")

    found = test_collection.find_one({"_test_id": "mongo-ping"}, {"_id": 0})
    print("[OK]  read back:", found)

    test_collection.delete_one({"_test_id": "mongo-ping"})
    print("[OK]  deleted test document")

    print("\n[PASS] mongo is working correctly\n")

except Exception as error:
    print("[FAIL] mongo error:", error)
    print("       make sure mongo is running on port 27017")

mongo_client.close()
