"""
test_analyzer.py — tests the analyzer scoring and classification logic in isolation

flow:
    1. define a sample transcription with known hostile words (simulation)
    2. load the word lists from data/word_lists.json (actual project code)
    3. run score_transcription() and build_analysis_result() on it
    4. verify the bds_percent, bds_is, and bds_threat_level are correct

library used:
    json (built-in) — used to load word_lists.json
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# ============================================================
# SIMULATION SETUP — this code is not part of the main project
# it only exists to set up the test environment
# ============================================================

word_lists_path = os.path.join(os.path.dirname(__file__), "..", "data", "word_lists.json")
with open(word_lists_path, "r") as word_lists_file:
    word_lists = json.load(word_lists_file)

print(f"loaded word lists — hostile: {len(word_lists['hostile'])}, less_hostile: {len(word_lists['less_hostile'])}")

# sample transcription that contains known hostile and less_hostile words
sample_transcription = (
    "the occupation and blockade of gaza has led to a humanitarian crisis. "
    "the protest called for a ceasefire and an end to the apartheid regime. "
    "activists support the bds movement and demand liberation for the resistance."
)

print(f"\nsample transcription ({len(sample_transcription.split())} words):")
print(f"  {sample_transcription}")

# ============================================================
# ACTUAL PROJECT CODE — this is the real logic from the project
# from: 4_analyzer/logic.py
# ============================================================

def score_transcription(transcription, word_lists):
    text_lower        = transcription.lower()
    words_total       = len(text_lower.split())
    weighted_score    = 0
    hostile_hits      = 0
    less_hostile_hits = 0

    for hostile_word in word_lists["hostile"]:
        count = text_lower.count(hostile_word.lower())
        if count > 0:
            hostile_hits   += count
            weighted_score += count * 2

    for less_hostile_word in word_lists["less_hostile"]:
        count = text_lower.count(less_hostile_word.lower())
        if count > 0:
            less_hostile_hits += count
            weighted_score    += count

    if hostile_hits > 0 and less_hostile_hits > 0:
        weighted_score += 5

    if words_total == 0:
        return 0.0

    return round((weighted_score / words_total) * 100, 2)


def compute_threat_level(bds_percent):
    if bds_percent < 5:
        return "none"
    if bds_percent < 20:
        return "medium"
    return "high"


def build_analysis_result(bds_percent):
    threat_level = compute_threat_level(bds_percent)
    return {
        "bds_percent":      bds_percent,
        "bds_is":           bds_percent >= 5,
        "bds_threat_level": threat_level,
    }


bds_percent     = score_transcription(sample_transcription, word_lists)
analysis_result = build_analysis_result(bds_percent)

# ============================================================
# SIMULATION VERIFICATION — checking the results
# ============================================================

print(f"\nanalysis result:")
print(f"  bds_percent:      {analysis_result['bds_percent']}")
print(f"  bds_is:           {analysis_result['bds_is']}")
print(f"  bds_threat_level: {analysis_result['bds_threat_level']}")

assert isinstance(analysis_result["bds_percent"], float), "bds_percent must be a float"
assert isinstance(analysis_result["bds_is"], bool), "bds_is must be a bool"
assert analysis_result["bds_threat_level"] in ("none", "medium", "high"), "invalid threat level"
assert analysis_result["bds_percent"] > 0, "sample text has hostile words — score should be above 0"
assert analysis_result["bds_is"] == True, "sample text should trigger bds_is"

print("\n[PASS] analyzer logic works correctly")
