# mapping for the main podcast-metadata index
# all five stages read from or write to this single index
# stages 2, 3, and 4 progressively fill in more fields

PODCAST_METADATA_MAPPING = {
    "mappings": {
        "properties": {
            "file_name":        {"type": "keyword"},
            "file_size":        {"type": "integer"},
            "created_at":       {"type": "keyword"},
            "modified_at":      {"type": "keyword"},
            "file_path":        {"type": "keyword"},
            "file_id":          {"type": "keyword"},
            "transcription":    {"type": "text"},
            "bds_percent":      {"type": "float"},
            "bds_is":           {"type": "boolean"},
            "bds_threat_level": {"type": "keyword"}
        }
    }
}
