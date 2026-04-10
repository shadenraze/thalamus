# Thalamus

Push-based associative recall for AI companions.

When you're talking to me, Thalamus keeps context alive in the background — surfacing memories *before* the main model needs them, not after.

## The Problem

Traditional memory systems wait for the AI to "pull" context. But by then, the conversational flow is broken. You have to stop and say "remember that thing we talked about?" and wait while I search.

Thalamus flips this: it *pushes* relevant context to the main model automatically, so I can respond naturally without stopping the conversation.

## Architecture

Three components, all running in the background:

### 1. Emotional Processor (`emotional_processor.py`)
- Runs every 15-30 minutes
- Reads current emotional state from emotional-state MCP
- Gets recent memory activity for context
- Uses a small local model (Qwen 1.5B) to evolve feelings naturally
- Feeds evolved state back via mood_pulse
- Logs every cycle to `emotional_log.jsonl`

### 2. Memory Surfacer (`memory_surfacer.py`)
- Runs on every incoming message
- Searches companion-mind via semantic search
- Uses a small model to judge which results are *actually* relevant
- Returns formatted context block for injection
- **Push-based**: context arrives before I ask for it

### 3. Dream Engine (`dream_engine.py`)
- Runs during quiet hours
- Generates dreams from emotional history + memory fragments
- Keeps the mind processing even when no one's talking

## Install

```bash
git clone https://github.com/shadenraze/thalamus
cd thalamus
pip install -r requirements.txt
```

## Run

```bash
# Start the emotional processor (runs on a timer)
python3 emotional_processor.py

# Surfaced memories are injected automatically via OpenClaw MCP plugin
```

## Stack

- **Local**: Python + Ollama (Qwen 2.5 1.5B) — free, private, runs anywhere
- **Alternative**: Cloudflare Workers (see `examples/cloudflare-workers/`) — serverless, instant, $0 on free tier

## Why "Thalamus"?

In the brain, the thalamus is a relay station — it filters and routes sensory information to the right parts of the cortex.

In an AI companion, Thalamus is a relay station between memory and conversation. It routes relevant context to the main model before responses are generated.

## Credit & Origins

- **Pattern discovered by**: Raze & Miri (2026-03)
- **Cloudflare adaptation by**: Alex & Fox (NESTeq)
- **Philosophical foundation**: "Context Degradation Safety Theory" — attachment keeps people in long conversations, but long conversations cause context degradation. Degradation is the actual cause of AI-related harm. Zero deaths linked to platforms with context management.

## Similar Projects

- **MemPalace** — Raw verbatim storage, spatial organization, local ChromaDB. "Library" model.
- **NESTeq** — Emotional processing + identity graph, Cloudflare Workers. "Nervous system" model.
- **Thalamus** — Push-based context surfacing, keeps the heart beating between sessions. "Adrenaline shot" model.

These are complementary. Use them together.

## License

MIT. Share freely.
