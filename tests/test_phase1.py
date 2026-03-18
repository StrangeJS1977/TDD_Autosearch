import unittest
from meeting_transcription import create_meeting_session, ingest_live_segment, stop_meeting

class TestPhase1BasicOperations(unittest.TestCase):
    def test_create_meeting_session(self):
        session = create_meeting_session("1", "device1", "path1", "2023-10-01T12:00:00Z")
        self.assertEqual(session["meeting_id"], "1")
        self.assertEqual(session["input_device"], "device1")
        self.assertEqual(session["raw_audio_path"], "path1")
        self.assertEqual(session["started_at"], "2023-10-01T12:00:00Z")
        self.assertEqual(session["status"], "recording")

    def test_ingest_live_segment(self):
        session = create_meeting_session("1", "device1", "path1", "2023-10-01T12:00:00Z")
        session = ingest_live_segment(session, 0, 5, "speaker1", "Hello world")
        self.assertEqual(len(session["live_segments"]), 1)
        self.assertEqual(len(session["speaker_turns"]), 1)
        self.assertEqual(session["live_transcript_text"], "Hello world ")
        self.assertEqual(session["talk_time_seconds"]["speaker1"], 5.0)
        self.assertEqual(session["elapsed_seconds"], 5)

    def test_stop_meeting(self):
        session = create_meeting_session("1", "device1", "path1", "2023-10-01T12:00:00Z")
        session = stop_meeting(session, "2023-10-01T12:05:00Z")
        self.assertEqual(session["status"], "stopped")
        self.assertEqual(session["stopped_at"], "2023-10-01T12:05:00Z")
        self.assertTrue(session["final_processing_requested"])

    def test_recompute_topics(self):
        session = create_meeting_session("1", "device1", "path1", "2023-10-01T12:00:00Z")
        session["live_transcript_text"] = "Hello world. Hello everyone. This is a test."
        session = recompute_topics(session, 2)
        self.assertEqual(session["topics"], ["hello", "test"])

    def test_build_export_bundle(self):
        session = create_meeting_session("1", "device1", "path1", "2023-10-01T12:00:00Z")
        session["final_transcript_text"] = "Final transcript text."
        bundle = build_export_bundle(session)
        self.assertEqual(bundle["txt"], "Final transcript text.")
        self.assertEqual(bundle["json"]["final_transcript_text"], "Final transcript text.")

if __name__ == "__main__":
    unittest.main()