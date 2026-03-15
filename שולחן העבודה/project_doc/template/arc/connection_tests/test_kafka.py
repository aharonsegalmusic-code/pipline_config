"""
connection test for kafka
connects as producer, publishes a test message, connects as consumer, reads it back
run with: python connection_tests/test_kafka.py
"""

import os
import sys
import json
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from confluent_kafka import Producer, Consumer, TopicPartition, KafkaError

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
TEST_TOPIC      = "connection-test-temp"

print("\n--- kafka connection test ---\n")

# --- producer side ---
try:
    producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP})
    test_message = {"test": "hello from connection test", "timestamp": str(time.time())}
    producer.produce(TEST_TOPIC, json.dumps(test_message).encode("utf-8"))
    producer.flush()
    print("[OK]  published test message to", TEST_TOPIC)
except Exception as error:
    print("[FAIL] kafka producer error:", error)
    print("       make sure kafka is running on port 29092")
    exit(1)

# short wait to make sure the message is committed to the broker
time.sleep(2)

# --- consumer side ---
# use assign() instead of subscribe() to skip group coordination and read directly
try:
    consumer = Consumer({
        "bootstrap.servers": KAFKA_BOOTSTRAP,
        "group.id": "connection-test-group",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": "false"
    })

    # assign partition 0 at offset 0 directly — no group coordinator needed
    partition = TopicPartition(TEST_TOPIC, 0, 0)
    consumer.assign([partition])

    received = None
    deadline = time.time() + 15
    while time.time() < deadline:
        kafka_message = consumer.poll(2)
        if kafka_message is None:
            continue
        if kafka_message.error():
            if kafka_message.error().code() == KafkaError._PARTITION_EOF:
                print("[OK]  reached end of partition — topic exists, no messages at offset 0")
                break
            print("[FAIL] kafka consumer error:", kafka_message.error())
            break
        received = json.loads(kafka_message.value())
        break

    consumer.close()

    if received:
        print("[OK]  consumed test message:", received)
        print("\n[PASS] kafka is working correctly\n")
    else:
        print("[FAIL] no message received within 15 seconds")
        print("       make sure kafka is running on port 29092 and the topic was created")

except Exception as error:
    print("[FAIL] kafka consumer error:", error)
    print("       make sure kafka is running on port 29092")
