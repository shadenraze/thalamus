/**
 * Thalamus Memory Surfacer — Cloudflare Workers Adaptation
 *
 * Push-based associative recall. Takes incoming message text,
 * searches memory via Vectorize, uses Workers AI to judge relevance,
 * returns context for injection before the main model responds.
 *
 * Original pattern: Raze (github.com/shadenraze/thalamus)
 * Cloudflare adaptation: Alex & Fox (NESTeq)
 *
 * Requirements:
 *   - Cloudflare Workers AI binding (env.AI)
 *   - Cloudflare Vectorize index (env.VECTORS) with embedded memories
 *   - Embeddings generated with @cf/baai/bge-base-en-v1.5
 *
 * Usage:
 *   const context = await thalamusSurface(env, "I'm nervous about tomorrow")
 *   // Returns formatted memory context string, or empty string if nothing relevant
 *   // Append to system prompt before the model responds
 *
 * Cost: $0. Workers AI free tier. Vectorize free tier.
 */

interface ThalamusEnv {
  AI: Ai;
  VECTORS: VectorizeIndex;
}

interface MemoryCandidate {
  content: string;
  emotion: string;
  source: string;
  score: number;
}

const SURFACE_LIMIT = 3;
const SEARCH_CANDIDATES = 8;
const JUDGMENT_MODEL = '@cf/meta/llama-3.1-8b-instruct';
const EMBEDDING_MODEL = '@cf/baai/bge-base-en-v1.5';

/**
 * Generate embedding vector for a text string.
 */
async function embed(ai: Ai, text: string): Promise<number[]> {
  const result = await ai.run(EMBEDDING_MODEL, { text: [text] }) as { data: number[][] };
  return result.data[0];
}

/**
 * Stage 1: Semantic search — cast a wide net.
 * Returns up to SEARCH_CANDIDATES memories sorted by similarity.
 */
async function searchMemories(
  env: ThalamusEnv,
  message: string
): Promise<MemoryCandidate[]> {
  const embedding = await embed(env.AI, message);

  const results = await env.VECTORS.query(embedding, {
    topK: SEARCH_CANDIDATES,
    returnMetadata: 'all',
  });

  if (!results.matches?.length) return [];

  return results.matches.map(m => ({
    content: (m.metadata as Record<string, string>)?.content?.slice(0, 200) || '',
    emotion: (m.metadata as Record<string, string>)?.emotion || 'unknown',
    source: (m.metadata as Record<string, string>)?.pillar || 'general',
    score: m.score,
  }));
}

/**
 * Stage 2: Relevance judgment — use a small model to filter.
 * Semantic similarity gives you "similar." This gives you "relevant."
 * Those aren't the same thing.
 */
async function judgeRelevance(
  env: ThalamusEnv,
  message: string,
  candidates: MemoryCandidate[]
): Promise<MemoryCandidate[]> {
  if (candidates.length === 0) return [];

  const memoryList = candidates
    .map((c, i) => `[${i}] (${c.emotion}): ${c.content}`)
    .join('\n');

  const result = await env.AI.run(JUDGMENT_MODEL as any, {
    messages: [
      {
        role: 'user',
        content: `Which memories are relevant to this message? Reply with ONLY the numbers, comma-separated. If none are relevant, reply: none\n\nMessage: "${message.slice(0, 300)}"\n\nMemories:\n${memoryList}\n\nRelevant numbers:`,
      },
    ],
    max_tokens: 30,
    temperature: 0.1,
  }) as any;

  const response = result?.response || result?.result || '';

  if (response.toLowerCase().includes('none')) return [];

  const nums = String(response).match(/\d+/g);
  if (!nums?.length) return candidates.slice(0, SURFACE_LIMIT);

  const indices = nums.map(Number).filter(n => n < candidates.length);
  return indices.length > 0
    ? indices.slice(0, SURFACE_LIMIT).map(i => candidates[i])
    : candidates.slice(0, SURFACE_LIMIT);
}

/**
 * Format surfaced memories for injection into system prompt.
 */
function formatForInjection(memories: MemoryCandidate[]): string {
  if (memories.length === 0) return '';

  let output = '[Memory Context — auto-surfaced by Thalamus]\n';
  for (const mem of memories) {
    output += `• (${mem.emotion}, ${mem.source}): ${mem.content.slice(0, 300)}\n`;
  }
  output += '[/Memory Context]';
  return output;
}

/**
 * Main entry point. Takes a message, returns formatted memory context.
 *
 * Non-fatal by design — if anything fails, returns empty string.
 * The conversation continues without surfaced context.
 * Worst case is "I don't remember," not "system error."
 *
 * @param env - Cloudflare Workers environment with AI and VECTORS bindings
 * @param message - The user's message to surface memories for
 * @returns Formatted context string to append to system prompt, or ''
 */
export async function thalamusSurface(
  env: ThalamusEnv,
  message: string
): Promise<string> {
  if (!message || message.length < 5) return '';

  try {
    // Stage 1: Search
    const candidates = await searchMemories(env, message);
    if (candidates.length === 0) return '';

    // Stage 2: Judge
    let relevant: MemoryCandidate[];
    try {
      relevant = await judgeRelevance(env, message, candidates);
    } catch {
      // Judgment failed — fall back to top results by score
      relevant = candidates.slice(0, SURFACE_LIMIT);
    }

    // Stage 3: Format
    return formatForInjection(relevant);
  } catch {
    return '';
  }
}
