"""
shared mongo connection — wraps MongoClient
call collection("name") to get a pymongo collection object
"""

from pymongo import MongoClient


class Mongo:

    def __init__(self, uri, db_name):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        self.db     = self.client[db_name]

    def collection(self, name):
        return self.db[name]

    def close(self):
        self.client.close()
