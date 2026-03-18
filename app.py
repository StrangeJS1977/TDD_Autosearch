from datetime import datetime
import re

def create_meeting_session(meeting_id, input_device, raw_audio_path, started_at):
    """
    Create a new meeting session with initial values.
    """
    return {
        "meeting_id": meeting_id,
        "input_device": input_device,
        "raw_audio_path": raw_audio_path,
        "started_at": started_at,
        "stopped_at": None,
        "status": "recording",
        "elapsed_seconds": 0,
        "live_segments": [],
        "speaker_turns": [],
        "talk_time_seconds": {},
        "topics": [],
        "live_transcript_text": "",
        "final_processing_requested": False,
        "final_transcript_text": "",
        "aligned_segments": [],
        "final_speaker_turns": [],
    }

def ingest_live_segment(session, start, end, speaker, text):
    """
    Ingest a live audio segment into the session.
    """
    session["live_segments"].append({"speaker": speaker, "start": start, "end": end, "text": text})
    session["speaker_turns"].append({"speaker": speaker, "start": start, "end": end})
    session["live_transcript_text"] += text + " "
    session["talk_time_seconds"][speaker] = round(session["talk_time_seconds"].get(speaker, 0) + (end - start), 6)
    session["elapsed_seconds"] = max(session["elapsed_seconds"], end)
    return session

def recompute_topics(session, max_topics=5):
    """
    Recompute the topics from the live transcript text.
    """
    stop_words = set("og i vi til det er om den de et en nu skal har på af for at med ja hej godmorgen vigtigt taler gennemgår".split())
    words = re.findall(r'[a-zæøåA-ZÆØÅ0-9_-]+', session["live_transcript_text"].lower())
    word_freq = {}
    word_positions = {}
    
    for i, word in enumerate(words):
        if word not in stop_words:
            if word not in word_freq:
                word_freq[word] = 0
                word_positions[word] = i
            word_freq[word] += 1
    
    sorted_words = sorted(word_freq.keys(), key=lambda word: (-word_freq[word], word_positions[word], word))
    session["topics"] = sorted_words[:max_topics]
    return session

def stop_meeting(session, stopped_at):
    """
    Stop the meeting session.
    """
    session["status"] = "stopped"
    session["stopped_at"] = stopped_at
    session["final_processing_requested"] = True
    return session

def apply_final_postprocessing(session, final_result):
    """
    Apply final post-processing to the session.
    """
    session["final_transcript_text"] = final_result["final_transcript_text"]
    session["aligned_segments"] = final_result["aligned_segments"]
    session["final_speaker_turns"] = final_result["final_speaker_turns"]
    session["status"] = "finalized"
    return session

def build_export_bundle(session):
    """
    Build an export bundle for the session.
    """
    return {
        "txt": session["final_transcript_text"],
        "json": dict(session)
    }

def build_dashboard_snapshot(session):
    """
    Build a dashboard snapshot for the session.
    """
    return {
        "meeting_id": session["meeting_id"],
        "elapsed_seconds": session["elapsed_seconds"],
        "realtime_transcript": session["live_transcript_text"],
        "speaker_turns": session["speaker_turns"],
        "topics": session["topics"],
        "talk_time_seconds": session["talk_time_seconds"],
        "status": session["status"]
    }