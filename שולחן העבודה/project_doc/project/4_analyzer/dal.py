"""
dal for 4_analyzer — fetches the transcription text from elasticsearch and writes analysis results back
"""


def get_transcription_from_es(elasticsearch_client, index_name, file_id):
    document = elasticsearch_client.get_document(index_name, file_id)
    return document.get("transcription", "")


def update_analysis_in_es(elasticsearch_client, index_name, file_id, analysis_result):
    elasticsearch_client.update_document(index_name, file_id, analysis_result)
