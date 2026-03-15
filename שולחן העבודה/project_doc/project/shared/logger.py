"""
shared logger — singleton logger that writes to both stdout and elasticsearch
every service calls Logger.get_logger() to get the same instance
"""

import logging
from elasticsearch import Elasticsearch
from datetime import datetime


class Logger:

    _logger = None

    @classmethod
    def get_logger(cls, name="podcast-system", es_host="http://localhost:9200",
                   log_index="system-logs", level=logging.DEBUG):
        if cls._logger:
            return cls._logger

        logger = logging.getLogger(name)
        logger.setLevel(level)

        if not logger.handlers:
            elasticsearch_client = Elasticsearch(es_host)

            class ESHandler(logging.Handler):
                def emit(self, record):
                    try:
                        elasticsearch_client.index(index=log_index, document={
                            "timestamp": datetime.utcnow().isoformat(),
                            "level":     record.levelname,
                            "logger":    record.name,
                            "message":   record.getMessage()
                        })
                    except Exception as error:
                        print(f"es log failed: {error}")

            logger.addHandler(ESHandler())
            logger.addHandler(logging.StreamHandler())

        cls._logger = logger
        return logger
