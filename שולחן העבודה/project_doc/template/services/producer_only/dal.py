"""
data access layer for the producer_only service — all database queries live here
gets: connection objects from the orchestrator
gives: data read from mongo, mysql, and elasticsearch to be published to kafka
"""

# --- MONGO ---

def get_all_from_collection_1(collection_1):
    # fetch all documents from collection_1, exclude mongo internal id
    cursor = collection_1.find({}, {"_id": 0})
    return list(cursor)


def get_all_from_collection_2(collection_2):
    # fetch all documents from collection_2, exclude mongo internal id
    cursor = collection_2.find({}, {"_id": 0})
    return list(cursor)


def find_in_collection_1(collection_1, filter_dict):
    # find documents in collection_1 matching the filter
    cursor = collection_1.find(filter_dict, {"_id": 0})
    return list(cursor)


# --- MYSQL ---

def get_all_from_table_1(mysql_client):
    # select all rows from table_1, newest first
    sql = """
        SELECT id, record_id, name, email, status, score, is_active, created_at
        FROM table_1
        ORDER BY id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def get_all_from_table_2(mysql_client):
    # select all rows from table_2, newest first
    sql = """
        SELECT id, record_id, table_1_id, description, value, category, processed_at
        FROM table_2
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

def search_in_es(es_client, index_name, field, value):
    # search elasticsearch for documents where a field matches a value
    query = {
        "query": {
            "match": {field: value}
        }
    }
    return es_client.search(index_name, query)


def get_all_from_es(es_client, index_name):
    # fetch all documents from the given elasticsearch index
    query = {"query": {"match_all": {}}}
    return es_client.search(index_name, query)
