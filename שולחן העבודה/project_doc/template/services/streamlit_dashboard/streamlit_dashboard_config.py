"""
loads environment variables for the streamlit_dashboard service
gets: env vars or local default values
gives: config attributes used during wiring in dashboard.py
"""

import os


class StreamlitDashboardConfig:

    def __init__(self):
        self.MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
        self.MONGO_DB  = os.getenv("MONGO_DB", "test_mongo_db")

        self.MYSQL_HOST     = os.getenv("MYSQL_HOST", "127.0.0.1")
        self.MYSQL_PORT     = int(os.getenv("MYSQL_PORT", "3306"))
        self.MYSQL_USER     = os.getenv("MYSQL_USER", "root")
        self.MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root_pwd")
        self.MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "test_db_sql")

        self.ES_HOST    = os.getenv("ES_HOST", "http://localhost:9200")
        self.ES_INDEX_1 = os.getenv("ES_INDEX_1", "test_index_1")
        self.ES_INDEX_2 = os.getenv("ES_INDEX_2", "test_index_2")
        self.LOG_INDEX  = os.getenv("LOG_INDEX", "system-logs")
