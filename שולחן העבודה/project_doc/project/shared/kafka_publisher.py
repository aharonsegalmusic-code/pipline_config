"""
shared kafka publisher — wraps confluent_kafka Producer
publish() handles json encoding, producing, and flushing in one call
"""

import json
from confluent_kafka import Producer


class KafkaPublisher:

    def __init__(self, bootstrap_servers, topic_name, logger):
        self.producer   = Producer({"bootstrap.servers": bootstrap_servers})
        self.topic_name = topic_name
        self.logger     = logger

    def publish(self, event):
        value = json.dumps(event).encode("utf-8")
        self.producer.produce(topic=self.topic_name, value=value)
        self.producer.flush()
        self.logger.info("published to %s", self.topic_name)
