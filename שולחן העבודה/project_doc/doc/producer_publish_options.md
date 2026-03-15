# Producer — Deduplication Options

When `producer_only` runs on a fixed interval it reads from the database and
publishes to Kafka. Without a dedup strategy it will republish every record
every tick, creating infinite duplicates downstream.

Three options — pick based on your use case.

---

## Option 1 — Run once then exit

The service publishes everything currently in the DB and the process ends.
No tracking needed at all.

```python
def start(self):
    self.publish_from_mongo()
    self.logger.info("done — exiting")
    # process ends here
```

**Use when:** bootstrap / seed style — you want to load the DB state into Kafka
once and then let the consumer handle it. Simple, zero overhead.

**Problem:** if you need continuous publishing of new records, this does not work.

---

## Option 2 — Python set in memory

Keep a set of already-published `record_id`s inside the orchestrator instance.

```python
def __init__(self, ...):
    self.already_published = set()

def publish_from_mongo(self):
    for row in rows:
        if row["record_id"] in self.already_published:
            continue
        self.kafka_publisher.publish(event)
        self.already_published.add(row["record_id"])
    self.kafka_publisher.flush()
```

**Use when:** the service runs continuously but restarts are rare and a
republish-on-restart is acceptable.

**Problem:** the set lives in process memory. Every container restart wipes it
and the service will republish everything from scratch.

---

## Option 3 — Redis cache

Store published `record_id`s in Redis so the state survives restarts and is
shared across multiple producer instances.

```python
def publish_from_mongo(self):
    for row in rows:
        cache_key = f"published:{row['record_id']}"
        if self.redis_client.exists(cache_key):
            continue
        self.kafka_publisher.publish(event)
        self.redis_client.set_cache(cache_key, 1, ttl=3600)  # ttl in seconds
    self.kafka_publisher.flush()
```

**Use when:** the service must run continuously, restarts happen (Docker,
crashes, deploys), or you may scale to multiple producer instances in parallel.

**TTL note:** `ttl=3600` means the key expires after 1 hour and the record
could be re-published. Set TTL to `None` for permanent dedup, or tune it to
match your data retention needs.

**Problem:** adds a Redis round-trip per record per tick. Negligible at low
volume, relevant at very high throughput.

---

## Summary

| Option         | Survives restart | Multi-instance safe | Complexity |
|----------------|-----------------|---------------------|------------|
| Run once       | N/A             | N/A                 | None       |
| Python set     | No              | No                  | Minimal    |
| Redis          | Yes             | Yes                 | Low        |
