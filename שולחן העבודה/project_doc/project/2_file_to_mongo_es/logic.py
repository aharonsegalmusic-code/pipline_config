"""
logic for 2_file_to_mongo_es — computes the file id and builds documents for mongo and elasticsearch
"""

import hashlib


def compute_file_id(file_path):
    # deterministic id — same file path always produces the same id
    return hashlib.md5(file_path.encode()).hexdigest()


def build_mongo_document(file_id, file_name, file_bytes):
    return {
        "file_id":      file_id,
        "file_name":    file_name,
        "file_content": file_bytes,
    }


def build_es_metadata(file_id, kafka_message):
    return {
        "file_id":     file_id,
        "file_name":   kafka_message["file_name"],
        "file_path":   kafka_message["file_path"],
        "file_size":   kafka_message["file_size"],
        "created_at":  kafka_message["created_at"],
        "modified_at": kafka_message["modified_at"],
    }
