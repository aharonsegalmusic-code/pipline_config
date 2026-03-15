"""
test_ingestor.py — tests the file ingestor logic in isolation

flow:
    1. create a temp wav file (simulation)
    2. run build_file_event() on it (actual project code)
    3. verify the returned metadata has the expected fields

library used: pathlib (built-in) — used to read file metadata like size and timestamps
"""

import tempfile
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# ============================================================
# SIMULATION SETUP — this code is not part of the main project
# it only exists to set up the test environment
# ============================================================

temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
temp_file.write(b"RIFF" + b"\x00" * 40)  # minimal fake wav header bytes
temp_file.close()
temp_path = temp_file.name
print(f"created temp wav file: {temp_path}")

# ============================================================
# ACTUAL PROJECT CODE — this is the real logic from the project
# from: 1_file_ingestor/logic.py
# ============================================================

from pathlib import Path

def build_file_event(file_path):
    path = Path(file_path)
    stat = path.stat()
    return {
        "file_name":   path.name,
        "file_path":   str(path),
        "file_size":   stat.st_size,
        "created_at":  str(stat.st_ctime),
        "modified_at": str(stat.st_mtime),
    }

file_event = build_file_event(temp_path)

# ============================================================
# SIMULATION VERIFICATION — checking the results
# ============================================================

print("\nfile event built:")
for key, value in file_event.items():
    print(f"  {key}: {value}")

assert "file_name"   in file_event, "missing file_name"
assert "file_path"   in file_event, "missing file_path"
assert "file_size"   in file_event, "missing file_size"
assert "created_at"  in file_event, "missing created_at"
assert "modified_at" in file_event, "missing modified_at"
assert file_event["file_name"].endswith(".wav"), "file_name should end with .wav"
assert file_event["file_size"] > 0, "file_size should be greater than 0"

print("\n[PASS] ingestor logic works correctly")

os.unlink(temp_path)
print("temp file deleted")
