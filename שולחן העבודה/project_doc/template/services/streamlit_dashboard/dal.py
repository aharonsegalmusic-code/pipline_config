"""
data access layer for the streamlit_dashboard service
gets: connection objects passed in from dashboard.py
gives: raw data from mongo, mysql, and elasticsearch for display
"""

# --- MONGO ---

def get_all_collection_1(collection_1):
    # fetch all documents from collection_1, exclude mongo _id
    cursor = collection_1.find({}, {"_id": 0})
    return list(cursor)


def get_all_collection_2(collection_2):
    # fetch all documents from collection_2, exclude mongo _id
    cursor = collection_2.find({}, {"_id": 0})
    return list(cursor)


def count_collection_1(collection_1):
    return collection_1.count_documents({})


def count_collection_2(collection_2):
    return collection_2.count_documents({})


# --- MYSQL ---

def get_all_table_1(mysql_client):
    # select all rows from table_1, newest first
    sql = """
        SELECT id, record_id, name, email, status, score, is_active, created_at
        FROM table_1
        ORDER BY id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def get_all_table_2(mysql_client):
    # select all rows from table_2, newest first
    sql = """
        SELECT id, record_id, table_1_id, description, value, category, processed_at
        FROM table_2
        ORDER BY id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def get_table_2_joined(mysql_client):
    # join table_2 to table_1 on foreign key, return combined columns
    sql = """
        SELECT table_1.record_id, table_1.name, table_1.email,
               table_2.description, table_2.value, table_2.category, table_2.processed_at
        FROM table_2
        JOIN table_1 ON table_2.table_1_id = table_1.id
        ORDER BY table_2.id DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def count_table_1(mysql_client):
    rows = mysql_client.fetch_all("SELECT COUNT(*) FROM table_1")
    return rows[0][0] if rows else 0


def count_table_2(mysql_client):
    rows = mysql_client.fetch_all("SELECT COUNT(*) FROM table_2")
    return rows[0][0] if rows else 0


def get_avg_score(mysql_client):
    # average score from table_1
    sql = """
        SELECT AVG(score)
        FROM table_1
    """.strip()
    rows = mysql_client.fetch_all(sql)
    value = rows[0][0] if rows else None
    return round(float(value), 2) if value is not None else 0.0


def get_status_counts(mysql_client):
    # count rows per status value in table_1
    sql = """
        SELECT status, COUNT(*) AS total
        FROM table_1
        GROUP BY status
        ORDER BY total DESC
    """.strip()
    return mysql_client.fetch_all(sql)


def get_category_counts(mysql_client):
    # count rows per category in table_2
    sql = """
        SELECT category, COUNT(*) AS total
        FROM table_2
        GROUP BY category
        ORDER BY total DESC
    """.strip()
    return mysql_client.fetch_all(sql)


# --- ELASTICSEARCH ---

def get_all_index_1(es_client, index_name):
    # fetch up to 100 documents from test_index_1
    query = {
        "query": {"match_all": {}},
        "size": 100
    }
    result = es_client.search(index_name, query)
    hits = result["hits"]["hits"]
    return [hit["_source"] for hit in hits]


def get_all_index_2(es_client, index_name):
    # fetch up to 100 documents from test_index_2
    query = {
        "query": {"match_all": {}},
        "size": 100
    }
    result = es_client.search(index_name, query)
    hits = result["hits"]["hits"]
    return [hit["_source"] for hit in hits]


def count_index(es_client, index_name):
    # get total document count for an index
    try:
        result = es_client.client.count(index=index_name)
        return result["count"]
    except Exception:
        return 0


def get_all_logs(es_client, log_index, size=50):
    # fetch the most recent log entries from the system-logs index
    query = {
        "query": {"match_all": {}},
        "sort": [{"timestamp": {"order": "desc"}}],
        "size": size
    }
    try:
        result = es_client.search(log_index, query)
        hits = result["hits"]["hits"]
        return [hit["_source"] for hit in hits]
    except Exception:
        return []
