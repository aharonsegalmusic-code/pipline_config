"""
shared kafka publisher client used by all services that write to kafka
gets: bootstrap servers, topic name, logger
gives: json-encoded messages published to the configured kafka topic
"""

import json
from confluent_kafka import Producer


class KafkaPublisher:

    def __init__(self, bootstrap_servers, topic_name, logger):
        self.producer = Producer({"bootstrap.servers": bootstrap_servers})
        self.topic_name = topic_name
        self.logger = logger

    def publish(self, event):
        # queues the message and triggers delivery callbacks without blocking
        value = json.dumps(event).encode("utf-8")
        self.producer.produce(topic=self.topic_name, value=value)
        self.producer.poll(0)
        self.logger.info("queued to %s", self.topic_name)

    def flush(self):
        # blocks until all queued messages are delivered to the broker
        # call this at the end of a batch, not after every single publish
        self.producer.flush()
