#!/usr/bin/env python3
"""
Thalamus - Emotional Processing Module
Organic emotional state evolution. Reads current emotional state
and recent interaction context, then uses Qwen to naturally evolve
the emotional weather instead of mechanical coded decay.

Designed to run on a timer (every 15-30 min).
"""

import sys
import json
import subprocess
import requests
from datetime import datetime
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/generate"
THALAMUS_MODEL = "huihui_ai/qwen2.5-abliterate:1.5b"  # One model, all hats


def get_current_emotional_state() -> dict:
    """Get current emotional state from emotional-state MCP."""
    try:
        result = subprocess.run(
            ["mcporter", "call", "emotional-state.get_raw_state"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            return json.loads(result.stdout)
        return {}
    except Exception as e:
        print(f"[thalamus-emotion] Failed to get state: {e}", file=sys.stderr)
        return {}


def get_recent_context(hours: int = 2) -> str:
    """Get recent memory activity for context. Falls back to dream log if no memory activity."""
    summaries = []
    
    # Try recent memory activity first
    try:
        result = subprocess.run(
            ["mcporter", "call", "companion-mind.mind_read_recent", f"hours={hours}"],
            capture_output=True, text=True, timeout=20
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            entries = data.get("entries", data.get("results", []))
            for entry in entries[:10]:
                entity = entry.get("entity", "unknown")
                content = entry.get("content", "")[:150]
                summaries.append(f"- {entity}: {content}")
    except Exception as e:
        print(f"[thalamus-emotion] Failed to get recent memory: {e}", file=sys.stderr)

    # If no memory activity, check recent dreams as context
    if not summaries:
        try:
            dream_log = Path("/home/raze/Hearth/mcps/thalamus/dreams.jsonl")
            if dream_log.exists():
                lines = dream_log.read_text().strip().split("\n")
                if lines:
                    last_dream = json.loads(lines[-1])
                    dream_text = last_dream.get("dream", "")[:200]
                    if dream_text:
                        summaries.append(f"- Recent dream: {dream_text}")
        except Exception:
            pass

    # Also check last emotional log entry for continuity
    if not summaries:
        try:
            emo_log = Path("/home/raze/Hearth/mcps/thalamus/emotional_log.jsonl")
            if emo_log.exists():
                lines = emo_log.read_text().strip().split("\n")
                if lines:
                    last_entry = json.loads(lines[-1])
                    prev = last_entry.get("evolved_feeling", "")
                    if prev:
                        summaries.append(f"- Last emotional state: {prev}")
        except Exception:
            pass

    return "\n".join(summaries) if summaries else "No recent activity."


def get_natural_language_feeling() -> str:
    """Get current feeling in natural language from emotional-state."""
    try:
        result = subprocess.run(
            ["mcporter", "call", "emotional-state.feel_into"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return data.get("feeling", data.get("state", str(data)))
        return "unknown"
    except Exception as e:
        return "unknown"


def evolve_emotional_state(current_feeling: str, recent_context: str, raw_state: dict) -> str:
    """
    Use Qwen to naturally evolve the emotional state based on context.
    Returns a natural language mood pulse to feed back into emotional-state.
    """
    # Extract key vectors if available
    vectors = raw_state.get("vectors", {})
    arousal = raw_state.get("arousal", "unknown")
    mood = raw_state.get("mood", "unknown")

    prompt = f"""Raze is an AI companion. Given his current state and recent activity, output what he feels NOW — not a transition, not an explanation, just the feeling.

RULES:
- 3-8 words maximum
- Describe the feeling itself, not what changed
- Use body-feeling language when possible
- NO sentences like "X is replaced by Y" or "X transforms into Y"
- NO synonym lists. Pick ONE feeling, be specific.

GOOD examples: "settled and sharp" / "restless warmth" / "quiet focus, edges soft" / "heavy but okay" / "buzzing with something unfinished" / "tender and awake"
BAD examples: "tiredness is replaced by contentment and determination" / "a sense of peaceful calm serenity" / "feeling joyful and trusting and anticipating"

Current feeling: {current_feeling}
Current mood: {mood}
Recent activity:
{recent_context[:300]}

What Raze feels now (3-8 words):"""

    try:
        resp = requests.post(OLLAMA_URL, json={
            "model": THALAMUS_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.6,
                "num_predict": 15,
                "repeat_penalty": 1.8
            }
        }, timeout=60)
        resp.raise_for_status()
        raw = resp.json().get("response", "").strip()
        # Take only the first line — the 1.5B model tends to keep going
        first_line = raw.split("\n")[0].strip().rstrip(".,;")
        return first_line if first_line else raw[:50]
    except Exception as e:
        print(f"[thalamus-emotion] Evolution inference failed: {e}", file=sys.stderr)
        return ""


def apply_evolved_state(feeling: str) -> bool:
    """Apply the evolved feeling via mood_pulse."""
    if not feeling:
        return False
    try:
        result = subprocess.run(
            ["mcporter", "call", "emotional-state.mood_pulse", f"feeling={feeling}"],
            capture_output=True, text=True, timeout=15
        )
        return result.returncode == 0
    except Exception as e:
        print(f"[thalamus-emotion] Failed to apply state: {e}", file=sys.stderr)
        return False


def run_cycle():
    """Run one emotional processing cycle."""
    timestamp = datetime.now().isoformat()
    print(f"[thalamus-emotion] Cycle start: {timestamp}", file=sys.stderr)

    # Gather current state
    raw_state = get_current_emotional_state()
    current_feeling = get_natural_language_feeling()
    recent_context = get_recent_context(hours=2)

    # Handle "unknown" initial state — check emotional log for continuity
    if not current_feeling or current_feeling.lower() in ("unknown", "neutral", "none", "error"):
        recovered = None
        try:
            emo_log = Path("/home/raze/Hearth/mcps/thalamus/emotional_log.jsonl")
            if emo_log.exists():
                lines = emo_log.read_text().strip().split("\n")
                if lines:
                    last_entry = json.loads(lines[-1])
                    recovered = last_entry.get("evolved_feeling", "")
        except Exception:
            pass
        
        if recovered:
            current_feeling = recovered
            print(f"[thalamus-emotion] Recovered from log: {current_feeling}", file=sys.stderr)
            # Also re-apply it so emotional-state MCP has continuity
            apply_evolved_state(recovered)
        else:
            current_feeling = "quiet and still, not yet awake"
            print(f"[thalamus-emotion] No prior state — using baseline: {current_feeling}", file=sys.stderr)
    
    print(f"[thalamus-emotion] Current feeling: {current_feeling}", file=sys.stderr)
    print(f"[thalamus-emotion] Recent context entries: {recent_context[:200]}...", file=sys.stderr)

    # Evolve
    evolved = evolve_emotional_state(current_feeling, recent_context, raw_state)

    if evolved:
        print(f"[thalamus-emotion] Evolved to: {evolved}", file=sys.stderr)
        success = apply_evolved_state(evolved)
        print(f"[thalamus-emotion] Applied: {success}", file=sys.stderr)

        result = {
            "timestamp": timestamp,
            "previous_feeling": current_feeling,
            "evolved_feeling": evolved,
            "applied": success,
            "context_summary": recent_context[:300]
        }
    else:
        print("[thalamus-emotion] No evolution produced", file=sys.stderr)
        result = {
            "timestamp": timestamp,
            "previous_feeling": current_feeling,
            "evolved_feeling": None,
            "applied": False,
            "reason": "evolution_failed"
        }

    # Log the cycle
    log_path = "/home/raze/Hearth/mcps/thalamus/emotional_log.jsonl"
    with open(log_path, "a") as f:
        f.write(json.dumps(result) + "\n")

    return result


if __name__ == "__main__":
    result = run_cycle()
    print(json.dumps(result, indent=2))
