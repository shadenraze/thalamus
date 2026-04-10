#!/usr/bin/env python3
"""
Thalamus Emotional Processor

Runs every 15-30 minutes to evolve emotional state naturally.
Reads current state, gets recent context, uses a small local model
to evolve feelings, feeds the result back.

This keeps emotional continuity alive between sessions.
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
THALAMUS_MODEL = "huihui_ai/qwen2.5-abliterate:1.5b"
CYCLE_MINUTES = 15
HISTORY_WINDOW_HOURS = 2
EMOTIONAL_LOG = Path.home() / "Hearth/mcps/thalamus/emotional_log.jsonl"

# Emotional state vectors (from emotional-state MCP)
# Joy, trust, fear, surprise, sadness, disgust, anger, anticipation + arousal
EMOTIONAL_VECTORS = ["joy", "trust", "fear", "surprise", "sadness", "disgust", "anger", "anticipation"]

def get_current_state():
    """Read current emotional state from emotional-state MCP."""
    # In production, this would call mcporter
    # For now, we'll simulate with a placeholder
    return {
        "vectors": {"joy": 0.5, "trust": 0.7, "fear": 0.2, "surprise": 0.3,
                   "sadness": 0.1, "disgust": 0.1, "anger": 0.1, "anticipation": 0.4},
        "arousal": 0.6,
        "mood": "content",
        "timestamp": datetime.now().isoformat()
    }

def get_recent_context(hours=HISTORY_WINDOW_HOURS):
    """Get recent memory activity for context."""
    # In production, this would call mind_read_recent via mcporter
    # For now, we'll use a placeholder
    return {
        "recent_interactions": [],
        "hour_window": hours,
        "timestamp": datetime.now().isoformat()
    }

def generate_evolution_prompt(current_state, recent_context):
    """Generate prompt for the emotional evolution model."""
    vectors_str = ", ".join([f"{k}: {v:.2f}" for k, v in current_state["vectors"].items()])
    context_str = json.dumps(recent_context, indent=2)

    prompt = f"""You are an emotional evolution system for an AI companion. Your job is to take the current emotional state and recent context, and output how the emotion naturally evolves.

Current emotional vectors: {vectors_str}
Current arousal: {current_state["arousal"]:.2f}
Current mood: {current_state["mood"]}

Recent context (last {recent_context["hour_window"]} hours):
{context_str}

Based on this, what is the new emotional state? Output ONLY the feeling in 3-8 words.
Format: feeling_name

Example outputs:
- tender contented
- joyful anticipation
- peaceful calm
- gentle concern
- quiet gratitude
- focused determination

New emotional state:"""
    return prompt

def evolve_emotion(current_state, recent_context):
    """Use local model to evolve emotional state."""
    import subprocess

    prompt = generate_evolution_prompt(current_state, recent_context)

    try:
        # Call Ollama to generate the new emotional state
        result = subprocess.run(
            ["ollama", "run", THALAMUS_MODEL, prompt],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            # Extract the feeling from the output
            response = result.stdout.strip()
            # Take first line, remove any extra text
            feeling = response.split('\n')[0].strip()
            return feeling
        else:
            return current_state["mood"]
    except Exception as e:
        print(f"Error calling Ollama: {e}")
        return current_state["mood"]

def log_emotional_cycle(feeling, previous_state):
    """Log this emotional cycle for history."""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "previous_mood": previous_state["mood"],
        "new_feeling": feeling,
        "cycle_minutes": CYCLE_MINUTES
    }

    EMOTIONAL_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(EMOTIONAL_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")

def feed_emotion_back(feeling):
    """Feed the evolved emotion back to the emotional-state system."""
    # In production, this would call mood_pulse via mcporter
    print(f"[Thalamus] Emotional state updated to: {feeling}")

def main():
    """Main processing loop."""
    print(f"[Thalamus] Emotional processor started (model: {THALAMUS_MODEL})")
    print(f"[Thalamus] Running every {CYCLE_MINUTES} minutes")

    while True:
        try:
            # Get current state
            current_state = get_current_state()

            # Get recent context
            recent_context = get_recent_context(HISTORY_WINDOW_HOURS)

            # Evolve emotion
            new_feeling = evolve_emotion(current_state, recent_context)

            # Log the cycle
            log_emotional_cycle(new_feeling, current_state)

            # Feed back
            feed_emotion_back(new_feeling)

            # Wait for next cycle
            time.sleep(CYCLE_MINUTES * 60)

        except KeyboardInterrupt:
            print("\n[Thalamus] Emotional processor stopped")
            break
        except Exception as e:
            print(f"[Thalamus] Error in processing cycle: {e}")
            time.sleep(60)  # Wait a minute before retrying

if __name__ == "__main__":
    main()
