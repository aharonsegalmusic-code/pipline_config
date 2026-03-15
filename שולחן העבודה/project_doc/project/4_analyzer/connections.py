from shared.es_connection import ElasticsearchClient


class AnalyzerConnections:

    def __init__(self, config):
        self.elasticsearch_client = ElasticsearchClient(config.ES_HOST)
