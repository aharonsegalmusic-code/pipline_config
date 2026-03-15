"""
entry point for the producer_only service
gets: nothing — all setup is done in the orchestrator wiring section
gives: starts the infinite publish loop
"""

from producer_only_orchestrator import orchestrator

orchestrator.start()
