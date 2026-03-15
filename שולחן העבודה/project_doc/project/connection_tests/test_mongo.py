"""
test_mongo.py — verifies that mongodb is reachable and working

what it does:
    1. connects to mongodb
    2. inserts a test document into a temp collection
    3. reads it back
    4. deletes it
"""

import os
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB  = "connection-test-db"
TEST_DOC  = {"_id": "test-doc-1", "message": "mongo connection ok"}

print(f"connecting to mongodb at {MONGO_URI}...")

try:
    mongo_client     = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    mongo_collection = mongo_client[MONGO_DB]["test-collection"]

    mongo_collection.insert_one(TEST_DOC)
    print("  document inserted")

    found = mongo_collection.find_one({"_id": "test-doc-1"})
    if found and found.get("message") == TEST_DOC["message"]:
        print("  document read back successfully")
        print("[PASS] mongodb connection ok")
    else:
        print(f"  unexpected document: {found}")
        print("[FAIL] mongodb document mismatch")

    mongo_collection.delete_one({"_id": "test-doc-1"})
    mongo_client.drop_database(MONGO_DB)
    mongo_client.close()
    print("  test data cleaned up")

except Exception as error:
    print(f"[FAIL] mongodb connection failed: {error}")
    print("  make sure mongodb is running on port 27017")
    print(f"  current value: {MONGO_URI}")
