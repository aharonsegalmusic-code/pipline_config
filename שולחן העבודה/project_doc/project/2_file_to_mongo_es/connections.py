from shared.mongo_connection import Mongo
from shared.es_connection import ElasticsearchClient


class FileToMongoEsConnections:

    def __init__(self, config):
        self.mongo_client         = Mongo(config.MONGO_URI, config.MONGO_DB)
        self.elasticsearch_client = ElasticsearchClient(config.ES_HOST)
