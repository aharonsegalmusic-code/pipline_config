"""
main logger for the project — logs to the terminal and to elasticsearch
gets: service name, es host, log index name
gives: a configured logger instance shared across the service
"""

import logging
from elasticsearch import Elasticsearch
from datetime import datetime


# mapping for the elasticsearch logs index
# this is applied once when the index is first created
LOGS_INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "timestamp": {"type": "date"},
            "level":     {"type": "keyword"},
            "logger":    {"type": "keyword"},
            "message":   {"type": "text"}
        }
    }
}


class Logger:

    _logger = None

    @classmethod
    def get_logger(cls, name="kafka-pipeline", es_host="http://localhost:9200",
                   log_index="system-logs", level=logging.DEBUG):
        if cls._logger:
            return cls._logger

        logger = logging.getLogger(name)
        logger.setLevel(level)

        if not logger.handlers:
            elasticsearch_client = Elasticsearch(es_host)

            # create the log index with the mapping if it does not already exist
            if not elasticsearch_client.indices.exists(index=log_index):
                elasticsearch_client.indices.create(index=log_index, mappings=LOGS_INDEX_MAPPING["mappings"])

            class ESHandler(logging.Handler):
                def emit(self, record):
                    try:
                        elasticsearch_client.index(index=log_index, document={
                            "timestamp": datetime.utcnow().isoformat(),
                            "level": record.levelname,
                            "logger": record.name,
                            "message": record.getMessage()
                        })
                    except Exception as error:
                        print(f"es log failed: {error}")

            # terminal handler with a readable format
            terminal_handler = logging.StreamHandler()
            terminal_handler.setFormatter(
                logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
            )

            logger.addHandler(ESHandler())
            logger.addHandler(terminal_handler)

        cls._logger = logger
        return cls._logger
