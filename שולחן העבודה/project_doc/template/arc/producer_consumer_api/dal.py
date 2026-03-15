"""
data access layer for the producer_consumer_api service
gets: connection objects from the router via app state
gives: data read from and written to mongo, mysql, and elasticsearch
"""

# --- MONGO ---

def get_all_from_collection_1(collection_1):
    cursor = collection_1.find({}, {"_id": 0})
    return list(cursor)


def insert_to_collection_1(collection_1, document):
    collection_1.insert_one(document)


def insert_to_collection_2(collection_2, document):
    collection_2.insert_one(document)


# --- MYSQL ---

def get_all_from_table_1(mysql_client):
    sql = """
        SELECT id, record_id, name, email, status, score, is_active, created_at
        FROM table_1
        ORDER BY id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def get_table_2_joined_with_table_1(mysql_client):
    sql = """
        SELECT table_1.record_id, table_1.name,
               table_2.description, table_2.value, table_2.category, table_2.processed_at
        FROM table_2
        JOIN table_1 ON table_2.table_1_id = table_1.id
        ORDER BY table_2.id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


# --- REDIS ---

def set_cache(redis_client, key, value, ttl=None):
    # store a value in redis; ttl is expiry in seconds
    redis_client.set_cache(key, value, ttl)


def get_cache(redis_client, key):
    # retrieve a cached value by key, returns None if missing
    return redis_client.get_cache(key)


def delete_cache(redis_client, key):
    # remove a key from the cache
    redis_client.delete_cache(key)


def exists_in_cache(redis_client, key):
    # check whether a key is present in the cache
    return redis_client.exists(key)


# --- ELASTICSEARCH ---

def index_to_es(es_client, index_name, doc_id, document):
    es_client.index_document(index_name, doc_id, document)


def search_in_es(es_client, index_name, field, value):
    query = {"query": {"match": {field: value}}}
    return es_client.search(index_name, query)
