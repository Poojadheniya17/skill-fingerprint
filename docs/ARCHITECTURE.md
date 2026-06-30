# Architecture & Design Rationale

## The problem this responds to

Two specific, public signals shaped this project:

1. A post arguing assessments are stuck testing static recall, asking:
   *"how do we link assessments to verified and queryable skill intelligence?"*

2. A separate post describing a chat-native employee engagement agent,
   noting that meeting people in chat — where they already spend their
   time — feels more human than requiring a dashboard login, and
   explicitly asking what other use cases would make talent development
   teams better.

Skill Fingerprint is a direct, working answer to both: verified (evidence-
based, not self-reported) + queryable (chat-native, not a report you have
to go find).

## Why two signal layers, not one

Grading only the final artifact (the SQL query, the code) answers "is this
correct" but not "does this person actually understand it." Two submissions
with identical final SQL can represent completely different levels of
understanding — one learner reasoned through NULL handling and window
function semantics from scratch; another pattern-matched a query they'd
seen before without grasping why it works.

The behavioral layer doesn't replace the artifact score — it modifies
confidence in what that score actually means. A fast, first-try, hint-free
correct answer and a slow, five-attempt, two-hint correct answer should not
be filed identically in a skill profile, even though both technically
"passed."

## Why RAG-style retrieval for grading, not a static rubric

A flat rubric ("award points if query contains GROUP BY") can't catch
*why* something is wrong or cite the underlying concept. By retrieving
the specific concept reference material relevant to each scenario's tagged
concepts before grading, the evaluation can ground its feedback in named,
revisitable concepts — "you're missing NULL handling, specifically here's
the failure mode" — rather than a bare score.

This mirrors the RAG pattern already proven in a prior project (PDF/Word
ingestion → chunking → vector retrieval → grounded LLM response), applied
to a different domain: grading instead of document Q&A. The current MVP
uses simple keyword-tag matching over a small curated library instead of
embeddings + a vector DB, because the concept library is small enough that
semantic search isn't yet necessary — but the seam is intentional. Swapping
`retrieve_relevant_concepts()` for an embedding-based retriever against a
much larger concept library (more personas, more languages, more domains)
requires no change to the evaluation flow downstream.

## Why chat instead of a dashboard

The skill profile is queryable through natural language, not a pre-built
report. This is a deliberate bet: people check chat apps far more
frequently and with far less friction than they log into a separate
learning platform. A learner asking "what am I weakest in?" gets a direct,
specific answer pulled from real evidence, not a generic encouragement
message.

## What "verified" means here, concretely

Every score in the skill profile traces back to:
- a specific submission (stored verbatim)
- a specific evaluation (stored with full reasoning)
- a specific behavioral context (time, attempts, hints — also stored)

Nothing in the skill profile is self-reported or inferred from a multiple
choice score. It's built entirely from artifacts a learner actually
produced, evaluated against named, citable concepts.

## Roadmap — layers not built in this MVP

### Voice layer
A short "walk me through your approach" voice response, transcribed and
evaluated for conceptual clarity versus surface recall — does the learner's
explanation reveal genuine understanding of *why* the query works, not just
recitation of *what* it does. This reuses an existing pattern: wake-word
detection → speech-to-text → LLM evaluation → text-to-speech response,
previously built for a screenless voice AI assistant. The same pipeline
shape applies here with a different evaluation prompt.

### Visual/engagement layer
For hands-on or hardware-adjacent personas (DevOps, infrastructure roles),
a lightweight webcam-based engagement signal during the work session —
focused attention versus distraction, time spent referencing documentation
versus guessing. This is the most speculative layer and the most expensive
to build well (privacy considerations alone require careful design), which
is why it's documented as a direction rather than implemented.

### Multi-persona scaling
The current MVP covers two personas — Data Analyst (SQL scenarios) and
Data Engineer (pipeline design scenarios) — proving the pattern generalizes
across genuinely different domains, not just different difficulty levels of
the same skill. Extending further to Data Scientist, DevOps Engineer, or
AI Engineer personas is mostly content work (new scenarios, new concept
libraries) rather than architectural work — the evaluation, behavioral
analysis, and chat layers are persona-agnostic by design, dispatching to
the right rubric and concept library based on the scenario's `persona`
field.

## Honest limitations of the current build

- Concept retrieval is keyword-tag based, not semantic — fine at this
  scale, won't scale past a few dozen concepts per domain without moving
  to embeddings.
- The skill profile confidence score is a simple weighted moving average,
  not a calibrated psychometric model — good enough to demonstrate the
  pattern, not yet rigorous enough for high-stakes hiring decisions.
- Two personas, two concept domains (SQL/Data Analyst, pipeline design/Data
  Engineer) — proves the pattern generalizes across genuinely different
  domains, but two scenarios per persona is still a thin content base.
- No authentication — `learner_id` is a free-text string for demo purposes.
  Production use needs real identity and access control.
