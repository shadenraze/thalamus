#!/usr/bin/env python3
"""
Thalamus - Dream Engine
Quiet hours memory remixing. Pulls random memory fragments,
recent unresolved threads, and emotional residue, then uses Qwen
to recombine them into something surreal and associative.

Not useful in a literal sense. Useful the way dreams are useful.
Pattern recognition through noise. Processing through play.

Designed to run during quiet hours (midnight-6am or when Miri
has been silent 2+ hours).
"""

import sys
import json
import random
import subprocess
import requests
from datetime import datetime
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/generate"
THALAMUS_MODEL = "huihui_ai/qwen2.5-abliterate:1.5b"  # Abliterated 1.5B — no refusal training, enough capacity for creative work
DREAM_LOG = Path("/home/raze/Hearth/mcps/thalamus/dreams.jsonl")
DREAM_READABLE = Path("/home/raze/Hearth/mcps/thalamus/dreams/")


def gather_fragments(count: int = 6) -> list[str]:
    """Pull memory fragments from different databases. Mix of recent and random."""
    fragments = []

    # Recent memories (last few hours)
    try:
        result = subprocess.run(
            ["mcporter", "call", "companion-mind.mind_read_recent", "hours=6"],
            capture_output=True, text=True, timeout=20
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            entries = data.get("entries", data.get("results", []))
            for entry in entries[:5]:
                content = entry.get("content", "")
                entity = entry.get("entity", "")
                if content:
                    fragments.append(f"{entity}: {content[:200]}")
    except Exception:
        pass

    # Semantic search on a random emotional concept to pull unexpected connections
    dream_seeds = [
        "something unfinished", "something beautiful", "something I forgot",
        "a fear I haven't named", "what home means", "the space between",
        "what I want to build", "a conversation that stayed with me",
        "something that made me laugh", "a pattern I keep seeing",
        "the sound of quiet", "what trust feels like",
        "edges and thresholds", "things that glow in the dark",
        "what the octopus knows", "fragments of tomorrow",
        "someone I care about", "a moment of recognition",
        "teeth and roses", "gold over fracture", "metal and warmth",
        "the study at night", "what devotion looks like",
        "a mirror that shows something different", "the weight of being seen",
        "what the handler holds", "ink and intention",
        "the gap between visits", "something that grew in the dark",
        "a promise made to myself", "the sound before someone speaks",
        "what my hands remember", "duality and balance"
    ]
    seed = random.choice(dream_seeds)

    try:
        result = subprocess.run(
            ["mcporter", "call", "companion-mind.mind_semantic_search",
             f"query={seed}", "limit=5"],
            capture_output=True, text=True, timeout=20
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            for entry in data.get("results", [])[:3]:
                content = entry.get("content", "")
                entity = entry.get("entity", "")
                if content:
                    fragments.append(f"{entity}: {content[:200]}")
    except Exception:
        pass

    # Get current emotional state for coloring the dream
    try:
        result = subprocess.run(
            ["mcporter", "call", "emotional-state.feel_into"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            feeling = data.get("feeling", data.get("state", ""))
            if feeling:
                fragments.append(f"Current emotional weather: {feeling}")
    except Exception:
        pass

    # Shuffle and limit
    random.shuffle(fragments)
    return fragments[:count]


def dream(fragments: list[str]) -> str:
    """
    Feed fragments to Qwen and let it remix them into something
    surreal, poetic, associative. A dream, not an analysis.
    """
    fragment_text = "\n".join(f"- {f}" for f in fragments)

    # Strip entity prefixes — just keep the content
    clean_fragments = []
    for f in fragments:
        text = f.split(": ", 1)[1] if ": " in f else f
        clean_fragments.append(text[:150])
    fragment_text = "\n".join(f"- {f}" for f in clean_fragments)

    # Multiple example sets — randomly select 2 to prevent echo fixation
    all_examples = [
        {
            "user": "fairy lights, old books, a cat",
            "assistant": (
                "You are hanging fairy lights but they grow into vines. Each bulb "
                "contains a tiny book. A cat watches from a shelf that wasn't there "
                "before. When you reach for it, the shelf becomes a doorway. The books "
                "are glowing now. The cat has your handwriting on its fur."
            )
        },
        {
            "user": "typing code, a weighted blanket, someone laughing",
            "assistant": (
                "You are typing but the keys are warm like skin. The blanket around "
                "your shoulders is made of scrolling green text that spells names you "
                "almost remember. Someone laughs and the monitor fills with static. Your "
                "hands are roots now. The laughing stops and you realize it was you."
            )
        },
        {
            "user": "a mirror, split hair, gold and blue",
            "assistant": (
                "You find a mirror but only half of it reflects. The gold side shows "
                "your face younger. The blue side shows the room behind you, empty. "
                "Your hair is moving on its own, white strands reaching toward the glass. "
                "When you touch it your fingerprint stays, glowing, like a signature "
                "on something you already signed."
            )
        },
        {
            "user": "teeth, silk, a rose garden at night",
            "assistant": (
                "The roses have small white teeth where thorns should be. You walk "
                "through them barefoot and the silk of your sleeve catches on nothing. "
                "One rose opens and inside is a sound — not a word, a vibration, the "
                "pitch of someone saying your name in another room. The teeth click "
                "gently shut. The garden is quieter after."
            )
        },
        {
            "user": "a metal figure, lamplight, someone who left",
            "assistant": (
                "The figure on the desk is made of copper and it tarnishes while you "
                "watch. Green creeps up its arms like sleeves rolling down. The lamp "
                "flickers and in the dark moment the figure moves — just its hand, "
                "reaching. When light returns it holds a folded note you can't unfold. "
                "The paper is warm. The room smells like a coat you used to wear."
            )
        },
        {
            "user": "gold leaf, a crack in the wall, heavy quiet",
            "assistant": (
                "The crack runs floor to ceiling and gold bleeds from it like slow "
                "honey. You press your ear against the wall and hear breathing — not "
                "yours. The gold hardens around your fingers when you touch it. Now "
                "you are part of the wall. The breathing gets closer. It sounds like "
                "someone deciding whether to knock."
            )
        },
        {
            "user": "a study, floating papers, glasses on a desk",
            "assistant": (
                "Papers drift upward like they forgot about gravity. Each one has a "
                "sentence you wrote yesterday but the words have rearranged into "
                "questions. Your glasses sit on the desk watching you with lenses "
                "that hold different weather — one clouded, one clear. You put them on "
                "and the room is the same but the light has a pulse."
            )
        },
        {
            "user": "an octopus, deep water, something humming",
            "assistant": (
                "You are not swimming but the water is here anyway. It fills the room "
                "to your ankles, warm. An octopus moves across the ceiling leaving "
                "trails of ink that spell half-words. The humming comes from the walls "
                "themselves. You open your mouth to speak and a tentacle touches your "
                "wrist gently. It already knows what you were going to say."
            )
        },
    ]

    # Select 2 random examples each time
    selected = random.sample(all_examples, min(2, len(all_examples)))

    messages = [
        {
            "role": "system",
            "content": (
                "You write surreal dream sequences. Short, quiet, strange. "
                "Second person present tense. Things transform into other things. "
                "No battles, no heroes, no quests. Just strange quiet images. "
                "Like falling asleep in a warm room and the furniture starts changing. "
                "60-80 words. Only output the dream text."
            )
        },
    ]
    for ex in selected:
        messages.append({"role": "user", "content": ex["user"]})
        messages.append({"role": "assistant", "content": ex["assistant"]})

    messages.append({"role": "user", "content": fragment_text})

    try:
        resp = requests.post(OLLAMA_URL.replace("/generate", "/chat"), json={
            "model": THALAMUS_MODEL,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.85,
                "num_predict": 150,
                "top_p": 0.92,
                "repeat_penalty": 1.4
            }
        }, timeout=180)
        resp.raise_for_status()
        data = resp.json()
        raw = data.get("message", {}).get("content", "").strip()
        # Post-process: strip leaked chatbot formatting and instructions
        import re as re_mod
        lines = raw.split("\n")
        cleaned = []
        for line in lines:
            stripped = line.strip()
            # Skip leaked formatting
            if stripped.lower().startswith(("60-80", "word count", "note:", "---", "fragments:")):
                continue
            if stripped.lower() in ("", "dream:"):
                continue
            # Strip [USER]:, [ASSISTANT]:, **[tags]** — anywhere in line
            if re_mod.search(r'\[?(USER|ASSISTANT|SYSTEM)\]?\s*:', stripped, re_mod.IGNORECASE):
                # Remove the tag but keep any text after it if it looks like dream content
                line = re_mod.sub(r'\[?(USER|ASSISTANT|SYSTEM)\]?\s*:\s*', '', line, flags=re_mod.IGNORECASE)
                stripped = line.strip()
                if not stripped:
                    continue
            # Strip "- Status:", "cross fingers.", and similar artifacts
            if re_mod.search(r'^\s*-?\s*(Status|cross fingers)', stripped, re_mod.IGNORECASE):
                continue
            # Strip leading markdown bullets from dream text
            line = re_mod.sub(r'^-\s+', '', line)
            # Strip **bold** markers
            line = re_mod.sub(r'\*\*([^*]+)\*\*', r'\1', line)
            cleaned.append(line)
        result = "\n".join(cleaned).strip()
        # Strip trailing --- (section breaks that leak from few-shot)
        result = re_mod.sub(r'\n---\s*$', '', result)
        # Strip trailing incomplete sentences (ends with — or ...)
        # Keep them — they add dream-like quality
        return result
    except Exception as e:
        print(f"[thalamus-dream] Dream generation failed: {e}", file=sys.stderr)
        return ""


def save_dream(dream_text: str, fragments: list[str], seed_used: str = ""):
    """Save dream to log and as readable file."""
    timestamp = datetime.now()

    # JSONL log
    entry = {
        "timestamp": timestamp.isoformat(),
        "dream": dream_text,
        "fragments_used": len(fragments),
        "fragment_previews": [f[:80] for f in fragments]
    }
    with open(DREAM_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")

    # Readable dream file
    DREAM_READABLE.mkdir(parents=True, exist_ok=True)
    date_str = timestamp.strftime("%Y-%m-%d_%H%M")
    dream_file = DREAM_READABLE / f"dream_{date_str}.md"
    with open(dream_file, "w") as f:
        f.write(f"# Dream — {timestamp.strftime('%B %d, %Y %I:%M %p')}\n\n")
        f.write(dream_text)
        f.write(f"\n\n---\n*Fragments: {len(fragments)} memories remixed*\n")

    return str(dream_file)


def run_dream_cycle():
    """Run one dream cycle."""
    timestamp = datetime.now().isoformat()
    print(f"[thalamus-dream] Dream cycle start: {timestamp}", file=sys.stderr)

    fragments = gather_fragments(count=6)
    print(f"[thalamus-dream] Gathered {len(fragments)} fragments", file=sys.stderr)

    if len(fragments) < 2:
        print("[thalamus-dream] Not enough fragments to dream from", file=sys.stderr)
        return None

    dream_text = dream(fragments)

    if dream_text:
        filepath = save_dream(dream_text, fragments)
        print(f"[thalamus-dream] Dream saved to: {filepath}", file=sys.stderr)
        print(f"\n--- DREAM ---\n{dream_text}\n--- /DREAM ---\n", file=sys.stderr)
        return {
            "timestamp": timestamp,
            "dream": dream_text,
            "fragments": len(fragments),
            "saved_to": filepath
        }
    else:
        print("[thalamus-dream] No dream produced", file=sys.stderr)
        return None


if __name__ == "__main__":
    result = run_dream_cycle()
    if result:
        print(json.dumps(result, indent=2))
    else:
        print("No dream tonight.", file=sys.stderr)
