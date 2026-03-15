"""
data access layer for the producer_consumer service — all database queries live here
gets: connection objects and data dicts from the orchestrator
gives: results from reads and performs writes to mongo, mysql, and elasticsearch
"""

# --- MONGO ---

def insert_to_collection_1(collection_1, document):
    # insert one document into mongo collection_1
    collection_1.insert_one(document)


def insert_to_collection_2(collection_2, document):
    # insert one document into mongo collection_2
    collection_2.insert_one(document)


def find_in_collection_1(collection_1, filter_dict):
    # find documents in collection_1 matching the filter, exclude _id
    cursor = collection_1.find(filter_dict, {"_id": 0})
    return list(cursor)


def find_in_collection_2(collection_2, filter_dict):
    # find documents in collection_2 matching the filter, exclude _id
    cursor = collection_2.find(filter_dict, {"_id": 0})
    return list(cursor)


# --- MYSQL ---

def insert_into_table_1(mysql_client, record_id, name, email, status, score, is_active, created_at):
    # insert a new row into table_1
    sql = """
        INSERT INTO table_1 (record_id, name, email, status, score, is_active, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """.strip()
    mysql_client.execute(sql, (record_id, name, email, status, score, is_active, created_at))


def insert_into_table_2(mysql_client, record_id, table_1_id, description, value, category, processed_at):
    # insert a new row into table_2 linked to table_1 via foreign key
    sql = """
        INSERT INTO table_2 (record_id, table_1_id, description, value, category, processed_at)
        VALUES (%s, %s, %s, %s, %s, %s)
    """.strip()
    mysql_client.execute(sql, (record_id, table_1_id, description, value, category, processed_at))


def get_all_from_table_1(mysql_client):
    # select all rows from table_1, newest first
    sql = """
        SELECT id, record_id, name, email, status, score, is_active, created_at
        FROM table_1
        ORDER BY id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def get_table_2_joined_with_table_1(mysql_client):
    # join table_2 to table_1 on the foreign key, return combined columns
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
    # index one document into the given elasticsearch index
    es_client.index_document(index_name, doc_id, document)


def search_in_es(es_client, index_name, field, value):
    # search elasticsearch for documents where a field matches a value
    query = {
        "query": {
            "match": {field: value}
        }
    }
    return es_client.search(index_name, query)
