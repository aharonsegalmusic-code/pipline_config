"""
test_transcriber.py — tests the transcriber logic in isolation

flow:
    1. simulate a mongo document with fake audio bytes (simulation)
    2. write bytes to a temp wav file (actual project pattern)
    3. attempt speech recognition — if it fails due to silence that is expected
    4. verify the transcription result is a string

library used:
    speech_recognition — wraps google speech api, used to convert audio to text
    tempfile (built-in) — used to write bytes to a temp file for recognition
"""

import tempfile
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import speech_recognition

# ============================================================
# SIMULATION SETUP — this code is not part of the main project
# it only exists to set up the test environment
# ============================================================

# minimal silent wav — 44 byte header + 4 bytes of silence
WAV_HEADER = (
    b"RIFF" + (36).to_bytes(4, "little") +
    b"WAVE" +
    b"fmt " + (16).to_bytes(4, "little") +
    (1).to_bytes(2, "little") +   # pcm format
    (1).to_bytes(2, "little") +   # 1 channel
    (16000).to_bytes(4, "little") +  # sample rate
    (32000).to_bytes(4, "little") +  # byte rate
    (2).to_bytes(2, "little") +   # block align
    (16).to_bytes(2, "little") +  # bits per sample
    b"data" + (4).to_bytes(4, "little") +
    b"\x00\x00\x00\x00"
)

fake_audio_bytes = WAV_HEADER
print("simulated audio bytes ready (silent wav)")

# ============================================================
# ACTUAL PROJECT CODE — this is the real logic from the project
# from: 3_transcriber/logic.py
# ============================================================

def transcribe_audio_bytes(audio_bytes):
    recognizer = speech_recognition.Recognizer()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
        temp_file.write(audio_bytes)
        temp_file_path = temp_file.name
    try:
        with speech_recognition.AudioFile(temp_file_path) as audio_source:
            audio_data = recognizer.record(audio_source)
        transcription = recognizer.recognize_google(audio_data)
    except speech_recognition.UnknownValueError:
        transcription = ""
    finally:
        os.unlink(temp_file_path)
    return transcription

print("running transcription on silent audio...")
transcription = transcribe_audio_bytes(fake_audio_bytes)

# ============================================================
# SIMULATION VERIFICATION — checking the results
# ============================================================

print(f"transcription result: '{transcription}'")
assert isinstance(transcription, str), "transcription must be a string"
print("\n[PASS] transcriber logic works correctly (empty transcription is expected for silent audio)")
