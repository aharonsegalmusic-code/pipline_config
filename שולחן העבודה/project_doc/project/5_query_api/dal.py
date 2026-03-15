"""
dal for 5_query_api — reads podcast metadata from elasticsearch and audio bytes from mongodb
"""


def get_all_files(elasticsearch_client, index_name):
    return elasticsearch_client.search(index_name, {"match_all": {}})


def get_file_by_id(elasticsearch_client, index_name, file_id):
    return elasticsearch_client.get_document(index_name, file_id)


def get_bds_files(elasticsearch_client, index_name):
    return elasticsearch_client.search(index_name, {"term": {"bds_is": True}})


def get_files_by_threat_level(elasticsearch_client, index_name, threat_level):
    return elasticsearch_client.search(index_name, {"term": {"bds_threat_level": threat_level}})


def get_audio_from_mongo(mongo_collection, file_id):
    document = mongo_collection.find_one({"file_id": file_id})
    if document is None:
        return None
    return document.get("file_bytes")
