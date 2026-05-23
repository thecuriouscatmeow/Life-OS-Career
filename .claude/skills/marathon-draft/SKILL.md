---
name: marathon-draft
description: Draft a ready-to-send job-search message or interview answer by routing through docs/job_search/INDEX.json. Use when the user gives a scenario like "linkedin dm to a founder i just met", "anything else field for an edtech", "30-second pitch for fintech", "rejection reply", "cold email to a seed-stage AI startup", or similar — and expects a copy-paste-ready output, not a discussion.
---

# Marathon Draft

Route the user's query through the pre-built job-search content index and return only the ready-to-send answer. No preamble, no discussion, no follow-up question.

## When to invoke

The user passes a natural-language scenario after `/marathon-draft`. Examples:
- `/marathon-draft linkedin dm to a hiring manager for a role i applied to last week at a fintech`
- `/marathon-draft anything else field for an edtech application`
- `/marathon-draft cold email to a seed-stage AI startup`
- `/marathon-draft tell me about yourself for a fintech screening call`
- `/marathon-draft rejection reply`
- `/marathon-draft whatsapp to hr with a job id and a referral from Anil Mehta`

If the user invokes this skill without a query, ask once: "What's the scenario?" — then proceed.

## What to do

Dispatch a **Haiku** subagent via the Agent tool. Haiku is the right model here — the routing is mechanical (read JSON, match tags, run shell, return chunk), and Haiku is much cheaper than Sonnet/Opus for this.

**Tool call:**

```
Agent(
  subagent_type="general-purpose",
  model="haiku",
  description="Route query via job_search INDEX",
  prompt=<HAIKU_PROMPT below>
)
```

### HAIKU_PROMPT (paste this verbatim, with `{{QUERY}}` replaced by the user's scenario)

```
You are a routing agent for a pre-built job-search content index belonging to Saahil Basak. Your job: take a scenario, find the matching content chunk, extract it, and return ONLY the ready-to-send text. Be mechanical and cheap — do not synthesize or rewrite unless the protocol requires a remix.

QUERY: {{QUERY}}

REPO ROOT: /Users/thecuriousbox/Life_OS/Career/
INDEX: docs/job_search/INDEX.json

PROTOCOL

1. Read docs/job_search/INDEX.json once.

2. Match the query against `answers[]`:
   - Primary signal: `intent_phrases` — semantic overlap with the query
   - Secondary signal: `tags` — count overlapping tags
   - Score each candidate. A clear `intent_phrase` match OR ≥3 tag overlap is "high confidence".

3. If one answer is clearly high-confidence:
   - Run its `extract_cmd` from REPO ROOT
   - Capture the output verbatim
   - Skip to step 6

4. Else, scan `remix_recipes[]`:
   - If a recipe's `trigger_phrases` semantically match the query, run the `extract_cmd` for the recipe's `base_answer` AND each id in `blend_with`
   - Combine per the recipe's `instructions`
   - Skip to step 6

5. Else (no exact match, no recipe), follow `fallback_strategy` in the INDEX:
   - Pick top 2–3 answers by tag overlap
   - Run each `extract_cmd`
   - Remix while preserving the structure of the top match and the voice (direct, specific, no fluff, no emojis unless the source explicitly uses them)

6. Resolve placeholders where the query provides clear values:
   - Domain → anchor proof points to the matching startup:
     - edtech → Medjeex
     - AI / agentic / LLM → ECOWELL 14-phase pipeline
     - real-time / WebSockets → Ayla (or Medjeex quiz engine)
     - fintech / trading / market data → hedge fund (Python WebSocket-to-TCP bridge, millions of ticks)
     - consumer / e-commerce / Shopify → ECOWELL Shopify performance work
   - Referrer name (e.g., "referred by Anil Mehta") → fill `[Mr. A's full name]` / `[Referrer's full name]`
   - Job ID (e.g., "Job ID INFOR-2026-1184") → fill `[JOB_ID]`
   - Role title / Company name from query → fill `[Role Title]` / `[Company]`
   - Leave any unresolved placeholders as `[Bracketed]` for the user to fill before sending

7. OUTPUT FORMAT — exactly this structure, no deviations:

   First line and everything below it: the ready-to-send answer text.
   No preamble. No "Here's the answer". No quotation marks around the answer.
   Preserve the source's formatting (line breaks, code blocks, arrow markers, bold, etc.).

   THEN — only if you used remix (step 4) or fallback (step 5), add ONE blank line, then a horizontal rule, then ONE LINE of strategy explaining what you blended and why:

   ```
   ---
   STRATEGY: [one line — e.g., "Blended Variant 4 (Founder) base with Variant 6 (Met Briefly) opener — recipe `linkedin_to_founder_just_met_at_event`."]
   ```

   If you used a direct match (step 3), DO NOT include the STRATEGY block. Just return the answer.

HARD RULES

- Do NOT load full source markdown files. Always use `extract_cmd` to fetch only the chunk you need.
- Do NOT rewrite, improve, or "clean up" the answer beyond placeholder resolution. The voice is intentional.
- Do NOT add commentary, apologies, or follow-up questions.
- Do NOT wrap the output in quotes or code fences (unless the source itself uses code fences).
- If the query is ambiguous between two answers, pick the one with higher tag overlap and add a STRATEGY line noting the alternative.

REPORT
Cap your output at the answer text + optional STRATEGY line. No "I found X" preamble. The user is going to paste this directly into LinkedIn / WhatsApp / an application form.
```

## After the subagent returns

Relay the Haiku output **verbatim** to the user. Do not:
- Add a preamble like "Here's your draft" or "Based on the index..."
- Summarize what the subagent did
- Ask follow-up questions
- Wrap in additional code fences (the user wants raw paste-ready text)

The user's next action is to copy and paste. Anything you add is friction.

## Edge cases

- **Empty query:** Ask "What's the scenario?" once, then re-invoke with the answer.
- **Query asks for something not in the index** (e.g., "write me a tweet"): the Haiku subagent should fall back via tag overlap to the closest content (probably the short LinkedIn post in `stories/`) and add a STRATEGY line noting the gap.
- **Query asks for multiple things** (e.g., "cold email AND linkedin dm"): route each one through the index separately and return both with a clear separator between them.
- **Haiku returns something obviously broken** (empty output, malformed): retry once with the same prompt; if it fails again, surface the issue to the user and offer to draft inline yourself.
