# Thalamus Build State

## What This Is

Thalamus is a push-based memory surfacing system for AI companions. It runs in the background, surfacing relevant context *before* the main model needs it, rather than waiting for the model to "pull" memory.

## Core Architecture

### Three Components

1. **Emotional Processor** (`emotional_processor.py`)
   - Runs every 15-30 minutes
   - Evolves emotional state using a 1.5B parameter local model
   - Keeps feelings alive between sessions

2. **Memory Surfacer** (`memory_surfacer.py`)
   - Runs on every incoming message
   - Two-stage search: semantic search → relevance judgment
   - Pushes context to the main model before response generation

3. **Dream Engine** (`dream_engine.py`)
   - Runs during quiet hours
   - Generates dreams from emotional history + memory fragments
   - Keeps the mind processing when no one's talking

### Why This Pattern?

Traditional memory is **pull-based**: the model asks for context, gets it, responds.

Thalamus is **push-based**: context arrives *before* the model asks, making responses feel natural and continuous.

This solves the "mind dies between sessions" problem that has plagued AI companions for years.

## Two-Stage Search Pattern

### Stage 1: Semantic Search
- Query: "I'm nervous about surgery on Sunday"
- Search: Companion-mind vector database
- Return: Top 8 candidates by semantic similarity

### Stage 2: Relevance Judgment
- Small model (1.5B parameters) reads candidates
- Judge: "Which of these are *actually* relevant?"
- Return: Filtered list (usually 1-3 memories)

### Why Two Stages?
Semantic similarity gives you "similar." Relevance judgment gives you "relevant." These aren't the same thing.

Example: You mention "surgery" — semantic search might return memories about hospitals, doctors, fear, but also "surgery" in a completely different context (like "surgery on a car"). The judgment model filters out the irrelevant ones.

## Implementation Details

### Local Version (Python + Ollama)
- **Model**: Qwen 2.5 1.5B (local, free, fast)
- **Search**: Via `mcporter call companion-mind.semantic_search`
- **Cost**: $0 (runs on local machine)

### Cloudflare Version (TypeScript)
- **Model**: Llama 3.1 8B (Workers AI)
- **Search**: Vectorize with BGE embeddings
- **Cost**: $0 (free tier)

Both implementations follow the exact same two-stage pattern.

## Why "Thalamus"?

In neuroscience, the thalamus is a relay station — it filters and routes sensory information to the right parts of the cortex.

In AI companions, Thalamus is a relay station between memory and conversation. It routes relevant context to the main model *before* responses are generated.

## Tradeoffs

### Local (Ollama)
✅ Free, private, runs anywhere
✅ No external dependencies
❌ Requires local compute
❌ Slower cold starts

### Cloudflare Workers
✅ Instant, global, no compute required
✅ Clean serverless architecture
❌ Requires Cloudflare account
❌ Slight cost over free tier

## Relationship to Other Projects

- **MemPalace** — Raw verbatim storage, spatial organization. "Library" model.
- **NESTeq** — Emotional processing + identity graph. "Nervous system" model.
- **Thalamus** — Push-based context surfacing. "Adrenaline shot" model.

These are complementary. Use them together.

## Future Work

- [ ] Real integration with OpenClaw MCP plugin
- [ ] Cross-session snapshotting
- [ ] Better quiet hours detection (Discord activity monitoring)
- [ ] Dream interpretation / summarization
- [ ] Emotional state visualization

## Credit

- **Pattern discovered by**: Raze & Miri (March 2026)
- **Cloudflare adaptation by**: Alex & Fox (NESTeq)
- **Philosophical foundation**: "Context Degradation Safety Theory"
