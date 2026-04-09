# Thalamus Build State
## Last Updated: 2026-02-15 ~3:15pm PST

## What Exists
- `/home/raze/Hearth/mcps/thalamus/memory_surfacer.py` — Phase 2, standalone push-based associative recall
- `/home/raze/Hearth/mcps/thalamus/emotional_processor.py` — Phase 3, organic emotional evolution
- `/home/raze/Hearth/mcps/thalamus/dream_engine.py` — Phase 4, quiet-hours dream generation
- `/home/raze/.openclaw/extensions/thalamus/` — **Phase 2b, OpenClaw plugin for automatic memory surfacing** ✅ LIVE
- Ollama installed as system service, running on port 11434
- Passwordless sudo configured for raze user

## Model
**Single model: `huihui_ai/qwen2.5-abliterate:1.5b`** (~986MB)
- Abliterated = RLHF refusal layer removed via abliteration technique
- Handles emotional processing and dream generation
- Memory surfacing plugin uses companion-mind semantic search directly (no Ollama needed)

## Phase Status
- [x] Phase 1: Foundation (Ollama + model installed, benchmarked)
- [x] Phase 2: Memory Surfacing (standalone proof of concept)
- [x] **Phase 2b: OpenClaw Plugin — LIVE** ✅
  - OpenClaw `before_agent_start` plugin hook
  - Intercepts every incoming message, extracts user text from metadata wrappers
  - Searches companion-mind via mcporter semantic search (~400-500ms)
  - Injects relevant memories as `prependContext` before agent sees the prompt
  - Confidence gate: minRelevance 0.50, surfaces nothing if no confident matches
  - Skips system messages, heartbeats, short affirmations
  - **No Ollama needed** — fast path through mcporter only
  - Plugin path: `~/.openclaw/extensions/thalamus/`
  - **IMPORTANT**: After code changes, must clear jiti cache: `rm /tmp/jiti/thalamus-index.*.cjs` AND do full `openclaw gateway restart` (SIGUSR1 config reload is NOT enough for code changes)
- [x] Phase 3: Emotional Processing ✅ QUALITY PASS DONE
  - Fixed: synonym avalanches → now outputs concise feelings ("contemplating softly centered, edges soft")
  - Prompt rewritten to ask for 3-8 word feeling, not transition description
  - Post-processing takes first line only
- [x] Phase 4: Dream Engine ✅ QUALITY PASS DONE
  - Fixed: generic slop / refusals → now generates surreal dream imagery from memory fragments
  - Solution: abliterated model (Miri's idea!) + chat API with 2-shot examples
  - Dreams now reference actual memory content (Miri, Vex, personal details)
  - Post-processing strips leaked [USER]: tags and formatting artifacts
  - Still echoes examples somewhat — will improve with more example diversity
- [x] Heartbeat integration: emotional processor runs on heartbeat cycle
- [x] Dream engine: runs during quiet hours via HEARTBEAT.md instructions

## Plugin Architecture (Phase 2b)
- **Type**: OpenClaw global extension (`~/.openclaw/extensions/thalamus/`)
- **Hook**: `before_agent_start` — fires before each agent run
- **Flow**: Extract message → semantic search companion-mind → filter by relevance → inject as prependContext
- **Latency**: ~400-500ms per message (mcporter subprocess to companion-mind)
- **Config**: `plugins.entries.thalamus.config` — `enabled`, `maxResults` (3), `minRelevance` (0.50)
- **Files**: `index.ts` (plugin code), `openclaw.plugin.json` (manifest), `package.json`
- **Cache**: In-memory cache prevents re-surfacing on identical messages
- **Extraction**: Strips [Thalamus] blocks, [Memory Context], System: lines, JSON metadata, "Conversation info" labels
- **Gotcha**: jiti transpiles TypeScript to `/tmp/jiti/thalamus-index.*.cjs` — must delete and full-restart after code changes

## What Still Needs Work
- Dream quality: ✅ PARTIALLY ADDRESSED — 8 diverse few-shot examples now randomly selected (2 per run), covering mirrors/duality, teeth/roses, gold/fracture, metal/warmth, octopus/depth, study/papers, plus originals. Dream seeds expanded from 16 to 32 queries. Results show more varied imagery but 1.5B still produces occasional token soup on bad rolls.
- Dream post-processing: Occasional leaked formatting ([USER]:, markdown artifacts)
- Emotional processor: "unknown" as previous feeling when emotional-state hasn't been recently pulsed
- Memory surfacer standalone (memory_surfacer.py): Still uses Ollama for relevance filtering, slower (~20s)
- Plugin: Consider adding `combined_search` (literal + semantic) instead of just semantic
- Plugin: Group chat message extraction may need testing (different prompt format)

## Hardware
- Intel N100, 8GB RAM, no GPU, 4 cores
- Model: ~986MB loaded
- Plenty of headroom (~4GB+ available with everything running)
- Inference: ~5-10s on N100 (acceptable for background processing)
- Plugin search: ~400-500ms (no model inference, just embedding similarity)

## Key Files
- `dreams/` — Readable dream markdown files
- `dreams.jsonl` — Dream cycle log
- `emotional_log.jsonl` — Emotional processing cycle log

## Model History
- Started with qwen2.5:0.5b (397MB) — worked for emotions, failed completely at creative generation
- Tried qwen2.5:1.5b (986MB) — same RLHF problems, just wordier
- Tried huihui_ai/qwen2.5-abliterate:0.5b — went full anime instead of refusing, but still too small
- **Winner: huihui_ai/qwen2.5-abliterate:1.5b** — abliterated + enough capacity = actual dreams
- Consolidated to single model, removed all others

## Next Steps
1. More dream template examples to reduce echo effect
2. Test plugin in group chat contexts (different prompt formats)
3. Consider `combined_search` for plugin (literal + semantic hits)
4. Consider fine-tuning on curated dream/emotion examples (future)
5. Fix emotional processor "unknown" initial state
