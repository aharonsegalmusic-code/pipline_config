"""
shared kafka consumer — wraps confluent_kafka Consumer
get_message() blocks until a valid message arrives and returns a plain python dict
all poll logic, error checking, and json decoding live here so orchestrators don't repeat it
"""

import json
from confluent_kafka import Consumer


class KafkaConsumerClient:

    def __init__(self, bootstrap_servers, group_id, logger):
        self.consumer = Consumer({
            "bootstrap.servers": bootstrap_servers,
            "group.id":          group_id,
            "auto.offset.reset": "earliest"
        })
        self.logger = logger

    def subscribe(self, topics):
        # --------------------------------------------------------
        # EXTRA: accept a single string as well as a list
        # reason: callers pass a single topic name — confluent_kafka requires a list
        # source: added by claude for usability
        # --------------------------------------------------------
        if isinstance(topics, str):
            topics = [topics]
        self.consumer.subscribe(topics)
        self.logger.info("subscribed to %s", topics)

    def get_message(self):
        while True:
            kafka_message = self.consumer.poll(5)
            if kafka_message is None:
                self.logger.info("no message, polling again...")
                continue
            if kafka_message.error():
                self.logger.error("kafka error: %s", kafka_message.error())
                continue
            value = kafka_message.value()
            if not value:
                self.logger.warning("empty message received")
                continue
            return json.loads(value)

    def close(self):
        self.consumer.close()
