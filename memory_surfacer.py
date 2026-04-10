#!/usr/bin/env python3
"""
Thalamus Memory Surfacer

Push-based associative recall.
Takes incoming message text, searches companion-mind via semantic search,
uses a small model to judge relevance, returns context for injection.

This is the "push" part — context arrives BEFORE the main model needs it.
"""

import json
import subprocess
from datetime import datetime

# Configuration
THALAMUS_MODEL = "huihui_ai/qwen2.5-abliterate:1.5b"
SEARCH_LIMIT = 8
SURFACE_LIMIT = 3

def call_companion_mind(query):
    """Search companion-mind via semantic search."""
    # In production, this would call:
    # mcporter call companion-mind.semantic_search query="<query>" limit=8
    # For now, we'll simulate
    return {
        "results": [
            {"content": "Memory 1 content", "entity": "test", "score": 0.95},
            {"content": "Memory 2 content", "entity": "test", "score": 0.90},
            {"content": "Memory 3 content", "entity": "test", "score": 0.85},
        ]
    }

def generate_judgment_prompt(message, candidates):
    """Generate prompt for relevance judgment."""
    candidates_text = "\n".join(
        f"[{i}] {c['content'][:200]}..."
        for i, c in enumerate(candidates)
    )

    prompt = f"""Which memories are relevant to this message? Reply with ONLY the numbers, comma-separated. If none are relevant, reply: none

Message: "{message[:300]}"

Memories:
{candidates_text}

Relevant numbers:"""
    return prompt

def judge_relevance(message, candidates):
    """Use small model to judge which memories are actually relevant."""
    if not candidates:
        return []

    prompt = generate_judgment_prompt(message, candidates)

    try:
        result = subprocess.run(
            ["ollama", "run", THALAMUS_MODEL, prompt],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            response = result.stdout.strip().lower()

            if "none" in response:
                return []

            # Extract numbers from response
            import re
            numbers = re.findall(r'\d+', response)

            if not numbers:
                # Fall back to top results by score
                return sorted(candidates, key=lambda x: x.get("score", 0), reverse=True)[:SURFACE_LIMIT]

            # Get the relevant candidates
            relevant = []
            for num_str in numbers:
                try:
                    idx = int(num_str)
                    if 0 <= idx < len(candidates):
                        relevant.append(candidates[idx])
                except ValueError:
                    continue

            if not relevant:
                # Fall back to top results by score
                return sorted(candidates, key=lambda x: x.get("score", 0), reverse=True)[:SURFACE_LIMIT]

            return relevant[:SURFACE_LIMIT]
        else:
            # Fall back to top results by score
            return sorted(candidates, key=lambda x: x.get("score", 0), reverse=True)[:SURFACE_LIMIT]
    except Exception as e:
        print(f"[Thalamus] Judgment error: {e}")
        # Fall back to top results by score
        return sorted(candidates, key=lambda x: x.get("score", 0), reverse=True)[:SURFACE_LIMIT]

def format_for_injection(memories):
    """Format surfaced memories for injection into system prompt."""
    if not memories:
        return ""

    output = "[Memory Context — auto-surfaced by Thalamus]\n"
    for mem in memories:
        entity = mem.get("entity", "unknown")
        content = mem.get("content", "")[:300]
        output += f"• {entity}: {content}\n"
    output += "[/Memory Context]"
    return output

def surface_memories(message):
    """
    Main entry point. Takes a message, returns formatted memory context.

    Non-fatal by design — if anything fails, returns empty string.
    The conversation continues without surfaced context.
    Worst case is "I don't remember," not "system error."

    Returns:
        Formatted context string to append to system prompt, or ''
    """
    if not message or len(message) < 5:
        return ""

    try:
        # Stage 1: Search
        search_result = call_companion_mind(message)
        candidates = search_result.get("results", [])

        if not candidates:
            return ""

        # Stage 2: Judge relevance
        relevant = judge_relevance(message, candidates)

        if not relevant:
            return ""

        # Stage 3: Format
        return format_for_injection(relevant)

    except Exception as e:
        print(f"[Thalamus] Surface error: {e}")
        return ""

def main():
    """Test the memory surfacer."""
    test_message = "I'm nervous about surgery on Sunday"

    print(f"[Thalamus] Testing memory surfacer")
    print(f"[Thalamus] Message: {test_message}")

    result = surface_memories(test_message)

    if result:
        print(f"\n[SURFACED CONTEXT]\n{result}\n")
    else:
        print("\n[No relevant memories found]\n")

if __name__ == "__main__":
    main()
