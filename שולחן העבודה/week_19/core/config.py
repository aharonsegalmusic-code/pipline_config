from elasticsearch import Elasticsearch

ES_URL = "http://localhost:9200"
INDEX_NAME = "events"

es = Elasticsearch(ES_URL)

INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "border":               {"type": "keyword"},
            "zone":                 {"type": "keyword"},
            "timestamp":            {"type": "date"},
            "people_count":         {"type": "integer"},
            "weapons_count":        {"type": "integer"},
            "vehicle_type":         {"type": "keyword"},
            "distance_from_fence_m":{"type": "float"},
            "visibility_quality":   {"type": "float"},
            "priority":             {"type": "keyword"},
        }
    },
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
    }
}
