"""
shared kafka consumer client used by all services that read from kafka
gets: bootstrap servers, group id, logger
gives: decoded python dict messages one at a time via get_message()
"""

import json
from confluent_kafka import Consumer


class KafkaConsumerClient:

    def __init__(self, bootstrap_servers, group_id, logger):
        self.consumer = Consumer({
            "bootstrap.servers": bootstrap_servers,
            "group.id": group_id,
            "auto.offset.reset": "earliest"
        })
        self.logger = logger

    def subscribe(self, topics):
        if isinstance(topics, str):
            topics = [topics]
        self.consumer.subscribe(topics)
        self.logger.info("subscribed to %s", topics)

    def get_message(self):
        # blocks until a valid message arrives, then returns it as a plain dict
        while True:
            kafka_message = self.consumer.poll(5)
            if kafka_message is None:
                self.logger.info("no message yet, polling again...")
                continue
            if kafka_message.error():
                self.logger.error("kafka error: %s", kafka_message.error())
                continue
            value = kafka_message.value()
            if not value:
                self.logger.info("empty message received, skipping")
                continue
            return json.loads(value)

    def close(self):
        self.consumer.close()
