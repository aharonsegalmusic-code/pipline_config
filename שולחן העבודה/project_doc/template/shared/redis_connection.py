"""
shared redis connection class used by all services that need redis
gets: redis host, port
gives: a connected redis client with helpers to set, get, delete, and check cache keys
"""

import json
import redis


class RedisClient:

    def __init__(self, host, port):
        self.client = redis.Redis(host=host, port=port, decode_responses=True)

    def set_cache(self, key, value, ttl=None):
        # store value as json string; ttl is expiry time in seconds (None = no expiry)
        serialized = json.dumps(value)
        if ttl:
            self.client.setex(key, ttl, serialized)
        else:
            self.client.set(key, serialized)

    def get_cache(self, key):
        # return deserialized value, or None if key does not exist
        raw = self.client.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    def delete_cache(self, key):
        # remove a key from redis
        self.client.delete(key)

    def exists(self, key):
        # return True if the key exists in redis
        return self.client.exists(key) > 0

    def close(self):
        self.client.close()
