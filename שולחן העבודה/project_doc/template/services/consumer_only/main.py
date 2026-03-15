"""
entry point for the consumer_only service
gets: nothing — all setup is done in the orchestrator wiring section
gives: starts the infinite consumer loop
"""

from consumer_only_orchestrator import orchestrator

orchestrator.start()
