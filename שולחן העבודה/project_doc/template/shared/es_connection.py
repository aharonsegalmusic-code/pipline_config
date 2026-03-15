"""
shared elasticsearch connection class used by all services that need elastic
gets: elasticsearch host url
gives: a connected es client with helpers to create indexes and index documents
"""

from elasticsearch import Elasticsearch


class ElasticsearchClient:

    def __init__(self, host):
        self.client = Elasticsearch(host)

    def setup_index(self, index_name, mapping):
        # create the index with explicit field mappings only if it does not exist yet
        if not self.client.indices.exists(index=index_name):
            self.client.indices.create(index=index_name, mappings=mapping["mappings"])

    def index_document(self, index_name, doc_id, document):
        self.client.index(index=index_name, id=doc_id, document=document)

    def search(self, index_name, query):
        # query is the full body dict — unpack it as keyword args for ES 8 api (body= was removed in ES 9)
        result = self.client.search(index=index_name, **query)
        return [hit["_source"] for hit in result["hits"]["hits"]]

    def close(self):
        self.client.close()
