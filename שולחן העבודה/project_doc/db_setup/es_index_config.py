"""
elasticsearch index mappings for all data indexes in the project
gets: nothing — these are static mapping definitions
gives: mapping dicts imported by each service orchestrator to create indexes at startup
"""

# mapping for test_index_1
# mirrors the fields of mongo collection_1 and mysql table_1
INDEX_1_MAPPING = {
    "mappings": {
        "properties": {
            "record_id":  {"type": "keyword"},
            "name":       {"type": "text"},
            "email":      {"type": "keyword"},
            "status":     {"type": "keyword"},
            "score":      {"type": "float"},
            "is_active":  {"type": "boolean"},
            "created_at": {"type": "keyword"},
            "tags":       {"type": "keyword"}
        }
    }
}

# mapping for test_index_2
# mirrors the fields of mongo collection_2 and mysql table_2
INDEX_2_MAPPING = {
    "mappings": {
        "properties": {
            "record_id":       {"type": "keyword"},
            "collection_1_id": {"type": "keyword"},
            "table_1_id":      {"type": "integer"},
            "description":     {"type": "text"},
            "value":           {"type": "float"},
            "category":        {"type": "keyword"},
            "processed_at":    {"type": "keyword"},
            "source":          {"type": "keyword"}
        }
    }
}
