import unittest
from meeting_transcription import create_meeting_session, ingest_live_segment, stop_meeting, build_dashboard_snapshot

class TestPhase1BasicOperations(unittest.TestCase):
    def test_create_meeting_session(self):
        session = create_meeting_session("1", "mic1", "/path/to/audio", "2023-10-01T10:00:00Z")
        self.assertEqual(session["meeting_id"], "1")
        self.assertEqual(session["status"], "recording")

    def test_ingest_live_segment(self):
        session = create_meeting_session("1", "mic1", "/path/to/audio", "2023-10-01T10:00:00Z")
        session = ingest_live_segment(session, 0, 10, "Alice", "Hello")
        self.assertEqual(session["live_segments"][0]["text"], "Hello")
        self.assertEqual(session["elapsed_seconds"], 10)

    def test_stop_meeting(self):
        session = create_meeting_session("1", "mic1", "/path/to/audio", "2023-10-01T10:00:00Z")
        session = stop_meeting(session, "2023-10-01T10:10:00Z")
        self.assertEqual(session["status"], "stopped")

    def test_build_dashboard_snapshot(self):
        session = create_meeting_session("1", "mic1", "/path/to/audio", "2023-10-01T10:00:00Z")
        session = ingest_live_segment(session, 0, 10, "Alice", "Hello")
        snapshot = build_dashboard_snapshot(session)
        self.assertEqual(snapshot["meeting_id"], "1")
        self.assertEqual(snapshot["elapsed_seconds"], 10)

    def test_recompute_topics_not_implemented(self):
        session = create_meeting_session("1", "mic1", "/path/to/audio", "2023-10-01T10:00:00Z")
        with self.assertRaises(NotImplementedError):
            recompute_topics(session)

if __name__ == "__main__":
    unittest.main()