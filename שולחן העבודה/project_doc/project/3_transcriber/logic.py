"""
logic for 3_transcriber — converts raw wav bytes to text using google speech api
speech_recognition requires a file path, not bytes, so bytes are written to a temp file first
"""

import speech_recognition
import tempfile
import os


def transcribe_audio(file_bytes):
    """
    writes bytes to a temp wav file, runs google speech recognition, then deletes the temp file
    speech_recognition cannot read bytes directly — it needs an actual file on disk
    """
    recognizer = speech_recognition.Recognizer()

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio_file:
        temp_audio_file.write(file_bytes)
        temp_file_path = temp_audio_file.name

    with speech_recognition.AudioFile(temp_file_path) as audio_source:
        audio_data = recognizer.record(audio_source)

    os.remove(temp_file_path)

    transcription = recognizer.recognize_google(audio_data)
    return transcription
