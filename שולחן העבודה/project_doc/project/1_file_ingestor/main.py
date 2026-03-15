"""
entry point for the 1_file_ingestor service
scans the podcast folder, publishes one kafka event per wav file, then exits
"""

from ingestor_orchestrator import orchestrator

orchestrator.run()
