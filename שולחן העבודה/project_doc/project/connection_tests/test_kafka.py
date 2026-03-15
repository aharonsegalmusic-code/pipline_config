"""
test_kafka.py — verifies that kafka is reachable and working

what it does:
    1. connects to kafka
    2. produces a test message to a temp topic
    3. consumes the message back
    4. deletes the temp topic
"""

import os
import json
from kafka import KafkaProducer, KafkaConsumer
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
TEST_TOPIC      = "connection-test-topic"
TEST_MESSAGE    = {"test": "kafka connection ok"}

print(f"connecting to kafka at {KAFKA_BOOTSTRAP}...")

try:
    admin_client = KafkaAdminClient(bootstrap_servers=KAFKA_BOOTSTRAP)
    try:
        admin_client.create_topics([NewTopic(name=TEST_TOPIC, num_partitions=1, replication_factor=1)])
    except TopicAlreadyExistsError:
        pass
    print("  topic created or already exists")

    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_serializer=lambda message: json.dumps(message).encode("utf-8")
    )
    producer.send(TEST_TOPIC, TEST_MESSAGE)
    producer.flush()
    producer.close()
    print("  message produced")

    consumer = KafkaConsumer(
        TEST_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        auto_offset_reset="earliest",
        consumer_timeout_ms=5000,
        value_deserializer=lambda raw: json.loads(raw.decode("utf-8"))
    )
    received = None
    for kafka_message in consumer:
        received = kafka_message.value
        break
    consumer.close()

    if received == TEST_MESSAGE:
        print("  message consumed successfully")
        print("[PASS] kafka connection ok")
    else:
        print(f"  unexpected message: {received}")
        print("[FAIL] kafka message mismatch")

    admin_client.delete_topics([TEST_TOPIC])
    admin_client.close()
    print("  test topic deleted")

except Exception as error:
    print(f"[FAIL] kafka connection failed: {error}")
    print("  make sure kafka is running and KAFKA_BOOTSTRAP is set correctly")
    print(f"  current value: {KAFKA_BOOTSTRAP}")
