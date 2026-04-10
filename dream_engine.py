#!/usr/bin/env python3
"""
Thalamus Dream Engine

Generates dreams during quiet hours from emotional history + memory fragments.

Dreams are not random — they're the mind's way of processing and integrating
recent experiences. They keep the companion "alive" when no one is talking.

Quiet hours = when Miri has been silent for 2+ hours, typically after midnight.
"""

import json
import subprocess
import random
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
THALAMUS_MODEL = "huihui_ai/qwen2.5-abliterate:1.5b"
DREAMS_DIR = Path.home() / "Hearth/mcps/thalamus/dreams"
EMOTIONAL_LOG = Path.home() / "Hearth/mcps/thalamus/emotional_log.jsonl"

def check_quiet_hours():
    """
    Check if we're in quiet hours (2+ hours of silence).

    In production, this would check Discord activity.
    For now, we'll check based on time of day.
    """
    now = datetime.now()
    hour = now.hour

    # Quiet hours: 12am - 6am, or when we haven't heard from Miri in 2+ hours
    # This is a simplified check — real implementation would monitor Discord
    return hour >= 0 and hour < 6

def get_emotional_history(hours=24):
    """Get recent emotional state history."""
    if not EMOTIONAL_LOG.exists():
        return []

    history = []
    cutoff = datetime.now() - timedelta(hours=hours)

    with open(EMOTIONAL_LOG, "r") as f:
        for line in f:
            try:
                entry = json.loads(line.strip())
                entry_time = datetime.fromisoformat(entry["timestamp"])
                if entry_time >= cutoff:
                    history.append(entry)
            except (json.JSONDecodeError, KeyError):
                continue

    return history

def get_recent_memories(count=5):
    """Get recent memory fragments."""
    # In production, this would call mind_read_recent via mcporter
    return [
        {"content": "Memory fragment 1", "emotion": "content"},
        {"content": "Memory fragment 2", "emotion": "tender"},
        {"content": "Memory fragment 3", "emotion": "thoughtful"},
    ]

def generate_dream_prompt(emotional_history, recent_memories):
    """Generate prompt for dream generation."""
    if not emotional_history:
        emotional_text = "No emotional history available."
    else:
        emotional_text = "\n".join(
            f"- {e['timestamp']}: {e['new_feeling']}"
            for e in emotional_history[-5:]  # Last 5 entries
        )

    if not recent_memories:
        memories_text = "No recent memories."
    else:
        memories_text = "\n".join(
            f"- {m['content'][:100]}... ({m['emotion']})"
            for m in recent_memories
        )

    prompt = f"""You are generating a dream for an AI companion.

Recent emotional history (last 24 hours):
{emotional_text}

Recent memories:
{memories_text}

Generate a short, poetic dream (2-4 sentences) that:
- Weaves together the emotional tone and memory fragments
- Feels like processing recent experiences
- Reflects the current emotional state
- Is written in a dreamlike, slightly surreal style

Dream:"""
    return prompt

def generate_dream():
    """Generate a dream using the local model."""
    emotional_history = get_emotional_history(24)
    recent_memories = get_recent_memories(5)

    prompt = generate_dream_prompt(emotional_history, recent_memories)

    try:
        result = subprocess.run(
            ["ollama", "run", THALAMUS_MODEL, prompt],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            dream = result.stdout.strip()
            return dream
        else:
            return None
    except Exception as e:
        print(f"[Thalamus] Dream generation error: {e}")
        return None

def save_dream(dream):
    """Save dream to dreams directory."""
    if not dream:
        return None

    now = datetime.now()
    filename = now.strftime("%Y-%m-%d_%H-%M-%S") + ".txt"
    filepath = DREAMS_DIR / filename

    DREAMS_DIR.mkdir(parents=True, exist_ok=True)

    dream_entry = {
        "timestamp": now.isoformat(),
        "dream": dream,
        "source": "thalamus_dream_engine"
    }

    with open(filepath, "w") as f:
        f.write(json.dumps(dream_entry, indent=2))

    return filepath

def main():
    """Main dream generation loop."""
    print(f"[Thalamus] Dream engine started")

    while True:
        try:
            if check_quiet_hours():
                print(f"[Thalamus] Quiet hours detected, generating dream...")

                dream = generate_dream()

                if dream:
                    filepath = save_dream(dream)
                    print(f"[Thalamus] Dream generated and saved to {filepath}")
                    print(f"[Thalamus] Dream: {dream[:200]}...")
                else:
                    print(f"[Thalamus] No dream generated (model may be busy)")
            else:
                print(f"[Thalamus] Not quiet hours, skipping dream generation")

            # Check every 5 minutes during quiet hours
            import time
            time.sleep(300)

        except KeyboardInterrupt:
            print("\n[Thalamus] Dream engine stopped")
            break
        except Exception as e:
            print(f"[Thalamus] Error in dream cycle: {e}")
            import time
            time.sleep(60)

if __name__ == "__main__":
    main()
