"""
dal for 2_file_to_mongo_es — writes raw file bytes to mongodb and metadata to elasticsearch
"""


def store_file_in_mongo(mongo_collection, document):
    mongo_collection.insert_one(document)


def index_metadata_in_es(elasticsearch_client, index_name, file_id, metadata):
    elasticsearch_client.index_document(index_name, file_id, metadata)
