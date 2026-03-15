"""
entry point for the producer_consumer service
gets: nothing — all setup is done in the orchestrator wiring section
gives: starts the infinite consume-process-publish loop
"""

from producer_consumer_orchestrator import orchestrator

orchestrator.start()
