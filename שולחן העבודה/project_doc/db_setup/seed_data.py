"""
mock data seeder for the kafka pipeline project
seeds: mongodb (collection_1, collection_2), mysql (table_1, table_2), elasticsearch (test_index_1, test_index_2)
run from project root: python db_setup/seed_data.py
covers: strings, floats, booleans, lists, integers, ISO datetimes, multiple enum values
"""

import os
import sys
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.mongo_connection import Mongo
from shared.mysql_connection import MySQLClient
from shared.es_connection import ElasticsearchClient
from db_setup.es_index_config import INDEX_1_MAPPING, INDEX_2_MAPPING

# ── connection config (local defaults) ──────────────────────────────────────
MONGO_URI    = os.getenv("MONGO_URI",      "mongodb://localhost:27017/")
MONGO_DB     = os.getenv("MONGO_DB",       "test_mongo_db")
MYSQL_HOST   = os.getenv("MYSQL_HOST",     "localhost")
MYSQL_PORT   = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER   = os.getenv("MYSQL_USER",     "root")
MYSQL_PASS   = os.getenv("MYSQL_PASSWORD", "rootpassword")
MYSQL_DB     = os.getenv("MYSQL_DATABASE", "test_db_sql")
ES_HOST      = os.getenv("ES_HOST",        "http://localhost:9200")
ES_INDEX_1   = os.getenv("ES_INDEX_1",     "test_index_1")
ES_INDEX_2   = os.getenv("ES_INDEX_2",     "test_index_2")

# ── helpers ──────────────────────────────────────────────────────────────────

def iso_ts(days_ago=0, hours_ago=0):
    dt = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


# ── seed data definitions ────────────────────────────────────────────────────

STATUSES    = ["active", "inactive", "pending", "archived"]
CATEGORIES  = ["batch", "real-time", "manual", "automated", "review"]
TAG_POOL    = ["vip", "verified", "new", "premium", "trial", "beta", "internal", "external"]

RECORDS = [
    {"record_id": "rec-001", "name": "Alice Goldberg",    "email": "alice@example.com",    "status": "active",   "score": 91.5,  "is_active": True,  "created_at": iso_ts(30), "tags": ["vip", "verified"]},
    {"record_id": "rec-002", "name": "Ben Shapiro",       "email": "ben@example.com",      "status": "active",   "score": 78.2,  "is_active": True,  "created_at": iso_ts(28), "tags": ["premium"]},
    {"record_id": "rec-003", "name": "Carla Santos",      "email": "carla@example.com",    "status": "pending",  "score": 55.0,  "is_active": True,  "created_at": iso_ts(25), "tags": ["new", "trial"]},
    {"record_id": "rec-004", "name": "David Levy",        "email": "david@example.com",    "status": "inactive", "score": 42.8,  "is_active": False, "created_at": iso_ts(22), "tags": ["internal"]},
    {"record_id": "rec-005", "name": "Eva Müller",        "email": "eva@example.com",      "status": "active",   "score": 88.0,  "is_active": True,  "created_at": iso_ts(20), "tags": ["vip", "beta"]},
    {"record_id": "rec-006", "name": "Frank Chen",        "email": "frank@example.com",    "status": "archived", "score": 12.3,  "is_active": False, "created_at": iso_ts(18), "tags": []},
    {"record_id": "rec-007", "name": "Grace Kim",         "email": "grace@example.com",    "status": "active",   "score": 95.1,  "is_active": True,  "created_at": iso_ts(15), "tags": ["vip", "verified", "premium"]},
    {"record_id": "rec-008", "name": "Hiro Tanaka",       "email": "hiro@example.com",     "status": "pending",  "score": 67.4,  "is_active": True,  "created_at": iso_ts(12), "tags": ["new"]},
    {"record_id": "rec-009", "name": "Iris Nakamura",     "email": "iris@example.com",     "status": "active",   "score": 80.9,  "is_active": True,  "created_at": iso_ts(10), "tags": ["external", "verified"]},
    {"record_id": "rec-010", "name": "Jake Okonkwo",      "email": "jake@example.com",     "status": "inactive", "score": 33.7,  "is_active": False, "created_at": iso_ts(8),  "tags": ["trial"]},
    {"record_id": "rec-011", "name": "Klara Novak",       "email": "klara@example.com",    "status": "active",   "score": 74.5,  "is_active": True,  "created_at": iso_ts(7),  "tags": ["premium", "verified"]},
    {"record_id": "rec-012", "name": "Leo Fischer",       "email": "leo@example.com",      "status": "active",   "score": 62.0,  "is_active": True,  "created_at": iso_ts(5),  "tags": ["beta"]},
    {"record_id": "rec-013", "name": "Maya Patel",        "email": "maya@example.com",     "status": "pending",  "score": 50.5,  "is_active": True,  "created_at": iso_ts(4),  "tags": ["new", "internal"]},
    {"record_id": "rec-014", "name": "Noah Williams",     "email": "noah@example.com",     "status": "archived", "score": 5.0,   "is_active": False, "created_at": iso_ts(3),  "tags": []},
    {"record_id": "rec-015", "name": "Olivia Johnson",    "email": "olivia@example.com",   "status": "active",   "score": 99.0,  "is_active": True,  "created_at": iso_ts(1),  "tags": ["vip", "verified", "premium", "external"]},
]

# one or two sub-records per record
SUB_RECORDS = [
    {"sub_record_id": "sub-001", "record_id": "rec-001", "description": "Initial batch processing run",            "value": 150.0,  "category": "batch",      "processed_at": iso_ts(29, 2)},
    {"sub_record_id": "sub-002", "record_id": "rec-001", "description": "Follow-up automated enrichment",          "value": 220.5,  "category": "automated",  "processed_at": iso_ts(28, 5)},
    {"sub_record_id": "sub-003", "record_id": "rec-002", "description": "Real-time stream ingestion",              "value": 87.3,   "category": "real-time",  "processed_at": iso_ts(27, 1)},
    {"sub_record_id": "sub-004", "record_id": "rec-003", "description": "Manual data review flagged",              "value": 0.0,    "category": "review",     "processed_at": iso_ts(24, 3)},
    {"sub_record_id": "sub-005", "record_id": "rec-004", "description": "Batch archive run completed",             "value": 310.8,  "category": "batch",      "processed_at": iso_ts(21, 6)},
    {"sub_record_id": "sub-006", "record_id": "rec-005", "description": "Automated scoring pipeline v2",           "value": 500.0,  "category": "automated",  "processed_at": iso_ts(19, 2)},
    {"sub_record_id": "sub-007", "record_id": "rec-005", "description": "Real-time alert triggered",               "value": 12.1,   "category": "real-time",  "processed_at": iso_ts(19, 1)},
    {"sub_record_id": "sub-008", "record_id": "rec-006", "description": "Manual override by admin",                "value": 0.0,    "category": "manual",     "processed_at": iso_ts(17, 4)},
    {"sub_record_id": "sub-009", "record_id": "rec-007", "description": "VIP batch tier-1 processing",             "value": 999.9,  "category": "batch",      "processed_at": iso_ts(14, 2)},
    {"sub_record_id": "sub-010", "record_id": "rec-007", "description": "Premium automated enrichment",            "value": 750.0,  "category": "automated",  "processed_at": iso_ts(14, 1)},
    {"sub_record_id": "sub-011", "record_id": "rec-008", "description": "Pending review: incomplete data",         "value": 30.0,   "category": "review",     "processed_at": iso_ts(11, 3)},
    {"sub_record_id": "sub-012", "record_id": "rec-009", "description": "Real-time external feed sync",            "value": 200.0,  "category": "real-time",  "processed_at": iso_ts(9, 2)},
    {"sub_record_id": "sub-013", "record_id": "rec-010", "description": "Trial batch run — limited quota",         "value": 5.5,    "category": "batch",      "processed_at": iso_ts(7, 5)},
    {"sub_record_id": "sub-014", "record_id": "rec-011", "description": "Premium real-time enrichment",            "value": 420.0,  "category": "real-time",  "processed_at": iso_ts(6, 3)},
    {"sub_record_id": "sub-015", "record_id": "rec-012", "description": "Beta feature automated test run",         "value": 100.0,  "category": "automated",  "processed_at": iso_ts(4, 2)},
    {"sub_record_id": "sub-016", "record_id": "rec-013", "description": "Manual entry from internal team",         "value": 0.0,    "category": "manual",     "processed_at": iso_ts(3, 4)},
    {"sub_record_id": "sub-017", "record_id": "rec-014", "description": "Archive cleanup sweep",                   "value": 0.0,    "category": "batch",      "processed_at": iso_ts(2, 6)},
    {"sub_record_id": "sub-018", "record_id": "rec-015", "description": "VIP real-time priority pipeline",         "value": 1500.0, "category": "real-time",  "processed_at": iso_ts(0, 3)},
    {"sub_record_id": "sub-019", "record_id": "rec-015", "description": "External automated audit pass",           "value": 850.0,  "category": "automated",  "processed_at": iso_ts(0, 1)},
    {"sub_record_id": "sub-020", "record_id": "rec-009", "description": "Second real-time sync event",             "value": 175.0,  "category": "real-time",  "processed_at": iso_ts(8, 4)},
]


# ── seeders ──────────────────────────────────────────────────────────────────

def seed_mongo(mongo):
    db = mongo.db
    col1 = mongo.collection("collection_1")
    col2 = mongo.collection("collection_2")

    # clear existing seed data
    col1.delete_many({})
    col2.delete_many({})

    col1.insert_many(RECORDS)
    print(f"  mongo collection_1: inserted {len(RECORDS)} documents")

    sub_docs = []
    for s in SUB_RECORDS:
        doc = dict(s)
        doc["source"] = "seed"
        sub_docs.append(doc)
    col2.insert_many(sub_docs)
    print(f"  mongo collection_2: inserted {len(sub_docs)} documents")


def seed_mysql(mysql_client):
    # clear existing data (table_2 first due to FK)
    mysql_client.execute("DELETE FROM table_2")
    mysql_client.execute("DELETE FROM table_1")
    mysql_client.execute("ALTER TABLE table_1 AUTO_INCREMENT = 1")
    mysql_client.execute("ALTER TABLE table_2 AUTO_INCREMENT = 1")

    # build a record_id -> auto-incremented id map
    record_id_to_pk = {}
    for rec in RECORDS:
        sql = """
            INSERT INTO table_1 (record_id, name, email, status, score, is_active, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """.strip()
        mysql_client.execute(sql, (
            rec["record_id"],
            rec["name"],
            rec["email"],
            rec["status"],
            rec["score"],
            rec["is_active"],
            rec["created_at"],
            iso_ts(),
        ))
        rows = mysql_client.fetch_all(
            "SELECT id FROM table_1 WHERE record_id = %s", (rec["record_id"],)
        )
        record_id_to_pk[rec["record_id"]] = rows[0][0]

    print(f"  mysql table_1: inserted {len(RECORDS)} rows")

    inserted_t2 = 0
    for sub in SUB_RECORDS:
        parent_pk = record_id_to_pk.get(sub["record_id"])
        if parent_pk is None:
            continue
        sql = """
            INSERT INTO table_2 (record_id, table_1_id, description, value, category, processed_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """.strip()
        mysql_client.execute(sql, (
            sub["sub_record_id"],
            parent_pk,
            sub["description"],
            sub["value"],
            sub["category"],
            sub["processed_at"],
        ))
        inserted_t2 += 1

    print(f"  mysql table_2: inserted {inserted_t2} rows")


def seed_elasticsearch(es_client):
    # ensure indexes exist
    es_client.setup_index(ES_INDEX_1, INDEX_1_MAPPING)
    es_client.setup_index(ES_INDEX_2, INDEX_2_MAPPING)

    # delete existing seed docs then re-index
    try:
        es_client.client.delete_by_query(index=ES_INDEX_1, body={"query": {"match_all": {}}})
        es_client.client.delete_by_query(index=ES_INDEX_2, body={"query": {"match_all": {}}})
        es_client.client.indices.refresh(index=ES_INDEX_1)
        es_client.client.indices.refresh(index=ES_INDEX_2)
    except Exception:
        pass  # indexes may be empty on first run

    for rec in RECORDS:
        doc = {k: v for k, v in rec.items() if k != "_id"}
        es_client.index_document(ES_INDEX_1, rec["record_id"], doc)
    print(f"  elasticsearch {ES_INDEX_1}: indexed {len(RECORDS)} documents")

    for sub in SUB_RECORDS:
        # build a record_id -> numeric PK mapping for ES index_2
        parent_pk = next(
            (i + 1 for i, r in enumerate(RECORDS) if r["record_id"] == sub["record_id"]),
            None
        )
        doc = {
            "record_id":       sub["sub_record_id"],
            "collection_1_id": sub["record_id"],
            "table_1_id":      parent_pk,
            "description":     sub["description"],
            "value":           sub["value"],
            "category":        sub["category"],
            "processed_at":    sub["processed_at"],
            "source":          "seed",
        }
        es_client.index_document(ES_INDEX_2, sub["sub_record_id"], doc)
    print(f"  elasticsearch {ES_INDEX_2}: indexed {len(SUB_RECORDS)} documents")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    print("seeding databases...")

    print("\n[mongodb]")
    mongo = Mongo(MONGO_URI, MONGO_DB)
    seed_mongo(mongo)
    mongo.close()

    print("\n[mysql]")
    mysql_client = MySQLClient(MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASS, MYSQL_DB)
    seed_mysql(mysql_client)
    mysql_client.close()

    print("\n[elasticsearch]")
    es_client = ElasticsearchClient(ES_HOST)
    seed_elasticsearch(es_client)
    es_client.close()

    print("\ndone — all databases seeded.")


if __name__ == "__main__":
    main()
