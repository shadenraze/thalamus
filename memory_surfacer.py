#!/usr/bin/env python3
"""
Thalamus - Memory Surfacing Module
Push-based associative recall. Takes incoming message text,
searches memory via companion-mind (already running), and returns
relevant context that should be surfaced before the main model responds.

Uses mcporter to call companion-mind's existing semantic search
(avoids loading heavy ML libs in a second process) and Qwen 2.5 0.5B
via Ollama to judge relevance.
"""

import sys
import json
import re
import subprocess
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
THALAMUS_MODEL = "huihui_ai/qwen2.5-abliterate:1.5b"  # One model, all hats

# How many to actually surface after relevance filtering
SURFACE_LIMIT = 3


def search_memories(query_text: str, limit: int = 8) -> list[dict]:
    """Search memories via companion-mind MCP (already running)."""
    try:
        result = subprocess.run(
            ["mcporter", "call", "companion-mind.mind_semantic_search",
             f"query={query_text}", f"limit={limit}"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            print(f"[thalamus] mcporter search failed: {result.stderr[:200]}", file=sys.stderr)
            return []

        data = json.loads(result.stdout)
        return data.get("results", [])

    except subprocess.TimeoutExpired:
        print("[thalamus] Memory search timed out", file=sys.stderr)
        return []
    except (json.JSONDecodeError, Exception) as e:
        print(f"[thalamus] Search parse error: {e}", file=sys.stderr)
        return []


def judge_relevance(message: str, memories: list[dict]) -> list[dict]:
    """
    Use Qwen to judge which memories are actually relevant
    to surface for this specific message.
    """
    if not memories:
        return []

    # Format memories for the prompt
    memory_text = ""
    for i, mem in enumerate(memories):
        content = mem.get("content", "")[:200]
        entity = mem.get("entity", "unknown")
        memory_text += f"\n[{i}] ({entity}): {content}"

    prompt = f"""Which memories are relevant to this message? Reply with ONLY the numbers.

Message: "{message}"

Memories:{memory_text}

Reply with ONLY the relevant memory numbers separated by commas. Example: 0, 2, 5
If none are relevant, reply: none"""

    try:
        resp = requests.post(OLLAMA_URL, json={
            "model": THALAMUS_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 50
            }
        }, timeout=60)
        resp.raise_for_status()
        result_text = resp.json().get("response", "[]").strip()

        # Parse indices - be very forgiving with format
        # Try JSON array first
        match = re.search(r'\[[\d,\s]*\]', result_text)
        if match:
            indices = json.loads(match.group())
            return [memories[i] for i in indices if isinstance(i, int) and i < len(memories)][:SURFACE_LIMIT]
        
        # Try comma-separated numbers
        nums = re.findall(r'\b(\d+)\b', result_text)
        if nums and "none" not in result_text.lower():
            indices = [int(n) for n in nums]
            return [memories[i] for i in indices if i < len(memories)][:SURFACE_LIMIT]
        
        return []

    except Exception as e:
        print(f"[thalamus] Relevance judgment failed: {e}", file=sys.stderr)
        # Fallback: return top results by similarity
        return memories[:SURFACE_LIMIT]


def surface(message: str) -> dict:
    """
    Main entry point. Takes a message, returns relevant memory context.
    """
    raw_memories = search_memories(message)

    if not raw_memories:
        return {"surfaced": [], "count": 0, "searched": 0}

    relevant = judge_relevance(message, raw_memories)

    surfaced = []
    for mem in relevant:
        surfaced.append({
            "entity": mem.get("entity", "unknown"),
            "content": mem.get("content", ""),
            "database": mem.get("database", "unknown"),
        })

    return {
        "surfaced": surfaced,
        "count": len(surfaced),
        "searched": len(raw_memories)
    }


def format_for_injection(result: dict) -> str:
    """Format surfaced memories as context text for injection."""
    if result["count"] == 0:
        return ""

    lines = ["[Memory Context - Auto-surfaced by Thalamus]"]
    for mem in result["surfaced"]:
        lines.append(f"• ({mem['entity']}, {mem['database']}): {mem['content'][:300]}")
    lines.append("[/Memory Context]")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python memory_surfacer.py <message>", file=sys.stderr)
        sys.exit(1)

    message = " ".join(sys.argv[1:])
    result = surface(message)

    if result["count"] > 0:
        print(format_for_injection(result))
    else:
        print("[thalamus] No relevant memories to surface.", file=sys.stderr)

    print(json.dumps(result, indent=2), file=sys.stderr)
