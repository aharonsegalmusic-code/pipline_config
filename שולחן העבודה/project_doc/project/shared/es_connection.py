"""
shared elasticsearch connection — wraps the elasticsearch v8 client
setup_index() must be called once at startup before indexing any documents
"""

from elasticsearch import Elasticsearch


class ElasticsearchClient:

    def __init__(self, host):
        self.client = Elasticsearch(host)

    def setup_index(self, index_name, mapping):
        if not self.client.indices.exists(index=index_name):
            self.client.indices.create(index=index_name, mappings=mapping["mappings"])

    def index_document(self, index_name, doc_id, document):
        self.client.index(index=index_name, id=doc_id, document=document)

    def update_document(self, index_name, doc_id, fields):
        self.client.update(index=index_name, id=doc_id, doc=fields)

    def get_document(self, index_name, doc_id):
        result = self.client.get(index=index_name, id=doc_id)
        return result["_source"]

    def search(self, index_name, query):
        result = self.client.search(index=index_name, query=query)
        return [hit["_source"] for hit in result["hits"]["hits"]]
