# Skill Fingerprint

**Evidence-based, chat-native skill verification engine.**

Built as a response to a real, public problem statement: traditional assessments
are stuck testing recall instead of verifying actual ability. This project
evaluates *real submitted work* against a grounded rubric, layers in
*behavioral signal* (how the work was produced, not just what was produced),
and exposes the result as a *queryable, conversational skill profile* —
plus a role readiness gate, drift tracking, an org-wide heatmap, and a
downloadable PDF case file.

Supports two personas out of the box: **Data Analyst** (SQL scenarios) and
**Data Engineer** (pipeline design scenarios).

## Why this exists

Most technical assessments check one thing: did you get the right answer.
That tells you almost nothing about *how* someone got there. Skill Fingerprint
evaluates two independent signal layers and combines them:

1. **Artifact layer** — the actual submitted work is graded by an LLM against
   a rubric, grounded in a small retrieval-based knowledge base of the
   relevant concepts (the same RAG pattern as
   [DocMind](https://github.com/Poojadheniya17/docmind), applied to
   evaluation instead of document Q&A).

2. **Behavioral layer** — time spent, attempt count, and hint usage are
   analyzed to flag signals correctness alone misses.

On top of those two layers, four features turn individual feedback into
something a talent leader can actually use:

3. **Role readiness gate** — a real threshold-based pass/fail against a named
   role profile (e.g. "Data Analyst, Junior"), with specific cited gaps —
   not a chat guess.

4. **Drift tracking** — every score is stored as a point-in-time event, so
   re-testing the same concept later shows whether confidence improved or
   declined, not just the current snapshot.

5. **Org-wide heatmap** — aggregates every learner's skill profile into a
   learner × concept grid with cohort averages and weakest/strongest
   concepts — the leap from "individual tool" to "talent allocation
   decision support."

6. **PDF case file export** — a real downloadable report combining the
   skill profile, readiness verdict, and submission log, reusing the
   same Claude/LLM-interpretation-to-ReportLab-PDF pattern proven in a
   prior production project.

## Architecture

```
skill-fingerprint/
├── backend/                       FastAPI application
│   ├── app/
│   │   ├── main.py                App entrypoint, route registration
│   │   ├── init_db.py             One-time SQLite table setup
│   │   ├── seed_demo_cohort.py    Seeds 9 fake learners for the heatmap demo
│   │   ├── core/
│   │   │   ├── config.py          Settings (.env driven)
│   │   │   └── database.py        SQLite persistence layer (incl. drift history)
│   │   ├── routes/
│   │   │   ├── evaluate.py        POST /api/evaluate — submit work, get scored
│   │   │   ├── profile.py         GET  /api/profile/{id} — queryable skill state
│   │   │   ├── chat.py            POST /api/chat — conversational profile access
│   │   │   ├── readiness.py       GET  /api/readiness/{id}/{role} — readiness gate
│   │   │   ├── drift.py           GET  /api/drift/{id} — improvement/decay trend
│   │   │   ├── heatmap.py         GET  /api/heatmap/ — org-wide cohort grid
│   │   │   └── case_file.py       GET  /api/case-file/{id} — PDF export
│   │   ├── services/
│   │   │   ├── evaluation_service.py    Groq LLM grading + RAG grounding
│   │   │   ├── behavioral_analysis.py   Time/attempts/hints → confidence signal
│   │   │   ├── chat_service.py          Conversational skill profile querying
│   │   │   ├── readiness_service.py     Threshold comparison against role profiles
│   │   │   ├── heatmap_service.py       Cohort aggregation
│   │   │   └── case_file_pdf.py         ReportLab PDF generation
│   │   └── knowledge_base/
│   │       ├── sql_concepts.py        Data Analyst concept library (RAG source)
│   │       ├── pipeline_concepts.py   Data Engineer concept library (RAG source)
│   │       ├── scenarios.py           Realistic, job-like scenario bank
│   │       └── role_profiles.py       Named role readiness thresholds
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── index.html                  Tabbed UI: scenario/chat, readiness, heatmap
└── docs/
    └── ARCHITECTURE.md             Design rationale, roadmap, what's next
```

## Setup

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your real GROQ_API_KEY (free, no card needed —
# get one at https://console.groq.com/keys)

python -m app.init_db                # creates the SQLite tables
python -m app.seed_demo_cohort       # populates 9 fake learners for the heatmap
uvicorn app.main:app --reload --port 8000
```

Backend will be running at `http://localhost:8000`. Interactive API docs
at `http://localhost:8000/docs`.

### 2. Frontend

No build step — just open the file:

```bash
cd frontend
open index.html        # macOS
# or just double-click index.html in your file explorer
```

It expects the backend at `http://localhost:8000` (configurable at the top
of the `<script>` block in `index.html`).

## Try it

1. Open `index.html` — three tabs across the top: Exhibit, Readiness gate, Org heatmap.
2. **Exhibit tab**: pick a persona and scenario, submit work, get scored
   feedback. Ask the chat panel "what am I weakest in?"
3. **Readiness gate tab**: enter a `learner_id` (try `cohort_member_01`
   through `cohort_member_09` from the seeded demo), pick a role, see the
   real pass/fail with cited gaps. Export the case file as a PDF.
4. **Org heatmap tab**: see all 9 seeded cohort members against every
   concept, cohort averages, and weakest/strongest concepts at a glance.

## What's deliberately out of scope for this MVP

- **Voice layer** — learner explains their reasoning aloud; evaluated for
  conceptual clarity vs. surface recall. Documented in `docs/ARCHITECTURE.md`.
- **Visual/engagement layer** — webcam-based engagement signal for
  hands-on/hardware-adjacent personas. Documented, not built.
- **Authentication** — `learner_id` is a free-text string for demo purposes.

## Stack

Python · FastAPI · SQLite · Groq (LLaMA 3.3 70B, free tier) · ReportLab ·
vanilla JS/HTML frontend
