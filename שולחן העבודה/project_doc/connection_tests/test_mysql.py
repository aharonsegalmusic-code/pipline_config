"""
connection test for mysql
connects, inserts a test row into table_1, reads it back, then deletes it
run with: python connection_tests/test_mysql.py
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shared.mysql_connection import MySQLClient

MYSQL_HOST     = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT     = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER     = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root_pwd")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "test_db_sql")

print("\n--- mysql connection test ---\n")

try:
    mysql_client = MySQLClient(MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE)
    print("[OK]  connected to mysql at", MYSQL_HOST, MYSQL_DATABASE)

    mysql_client.execute(
        "INSERT INTO table_1 (record_id, name, email, status) VALUES (%s, %s, %s, %s)",
        ("_test-001", "_test_user", "test@test.com", "active")
    )
    print("[OK]  inserted test row into table_1")

    rows = mysql_client.fetch_all(
        "SELECT record_id, name FROM table_1 WHERE record_id = %s",
        ("_test-001",)
    )
    print("[OK]  read back:", rows)

    mysql_client.execute(
        "DELETE FROM table_1 WHERE record_id = %s",
        ("_test-001",)
    )
    print("[OK]  deleted test row")

    print("\n[PASS] mysql is working correctly\n")
    mysql_client.close()

except Exception as error:
    print("[FAIL] mysql error:", error)
    print("       make sure mysql is running on port 3306")
    print("       make sure test_db_sql exists — run: mysql -u root -p < db_setup/init_db.sql")
