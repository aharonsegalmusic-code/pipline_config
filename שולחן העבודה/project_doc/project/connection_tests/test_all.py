"""
test_all.py — runs all connection tests in sequence and prints a summary

usage: python connection_tests/test_all.py
"""

import subprocess
import sys

tests = [
    ("kafka",         "connection_tests/test_kafka.py"),
    ("mongodb",       "connection_tests/test_mongo.py"),
    ("elasticsearch", "connection_tests/test_elasticsearch.py"),
]

results = []

for name, script_path in tests:
    print(f"\n--- testing {name} ---")
    result = subprocess.run([sys.executable, script_path], capture_output=False)
    passed = result.returncode == 0
    results.append((name, passed))

print("\n" + "=" * 40)
print("connection test summary")
print("=" * 40)

all_passed = True
for name, passed in results:
    status = "PASS" if passed else "FAIL"
    if not passed:
        all_passed = False
    print(f"  {status}  {name}")

print("=" * 40)
if all_passed:
    print("all connections ok — ready to run the project")
else:
    print("some connections failed — check the output above for details")
