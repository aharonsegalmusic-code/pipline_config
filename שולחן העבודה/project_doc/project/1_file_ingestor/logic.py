"""
logic for 1_file_ingestor — builds the kafka event payload from a file path
"""

from pathlib import Path


def build_file_event(file_path):
    path  = Path(file_path)
    stats = path.stat()
    return {
        "file_name":   path.name,
        "file_path":   str(path.resolve()),
        "file_size":   stats.st_size,
        "created_at":  str(stats.st_ctime),
        "modified_at": str(stats.st_mtime),
    }
