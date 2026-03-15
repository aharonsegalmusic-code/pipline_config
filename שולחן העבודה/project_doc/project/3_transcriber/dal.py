"""
dal for 3_transcriber — fetches audio bytes from mongodb and writes transcription to elasticsearch
"""


def get_file_from_mongo(mongo_collection, file_id):
    return mongo_collection.find_one({"file_id": file_id}, {"_id": 0})


def update_transcription_in_es(elasticsearch_client, index_name, file_id, transcription):
    elasticsearch_client.update_document(index_name, file_id, {"transcription": transcription})
