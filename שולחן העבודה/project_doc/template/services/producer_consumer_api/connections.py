"""
creates all database connection objects for the producer_consumer_api service
gets: a config object with connection strings and credentials
gives: ready-to-use mongo, mysql, and elasticsearch instances
"""

from shared.mongo_connection import Mongo
from shared.es_connection import ElasticsearchClient
from shared.mysql_connection import MySQLClient
from shared.redis_connection import RedisClient


class ProducerConsumerApiConnections:

    def __init__(self, config):
        self.mongo_client = Mongo(config.MONGO_URI, config.MONGO_DB)
        self.es_client    = ElasticsearchClient(config.ES_HOST)
        self.mysql_client = MySQLClient(
            config.MYSQL_HOST,
            config.MYSQL_PORT,
            config.MYSQL_USER,
            config.MYSQL_PASSWORD,
            config.MYSQL_DATABASE
        )
        self.redis_client = RedisClient(config.REDIS_HOST, config.REDIS_PORT)
