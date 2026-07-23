<div align="center">

# 🧠 AIVOA Co-Pilot — AI-Powered Customer Complaint Management System

**A conversational, document-aware complaint intake platform for regulated (pharma/QA) environments — turning unstructured complaints into structured, risk-assessed records in seconds.**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agent%20Orchestration-1C3C3C)](https://langchain-ai.github.io/langgraph/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.3-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0%20Async-D71F00)](https://www.sqlalchemy.org/)

</div>

---

## 📌 Overview

Manually logging a product complaint — reading a pharmacy email, a distributor PDF, or a customer call note, then re-typing it into a form with a batch number, dates, and a severity rating — is slow and error-prone, especially in a quality/regulatory context where every complaint needs a defensible severity call and audit trail.

**AIVOA Co-Pilot** replaces that manual step with a chat-first workspace: a user pastes a message or drops a document (PDF / DOCX / TXT / EML), and an agent pipeline extracts the structured fields (product, batch/lot number, manufacturing & expiry dates, affected quantity, complaint type), runs a **severity assessment** (Minor / Major / Critical) with a documented **recommended next action**, and live-populates a review-ready form — while keeping a full audit trail of every assessment.

Built as a full-stack reference implementation of an **agentic, tool-using system**: a FastAPI backend orchestrated with **LangGraph** as an explicit state machine, and a React + Redux Toolkit + TypeScript frontend with a split "form + copilot" workspace.

---

## ✨ Key Features

| | |
|---|---|
| 💬 **Conversational intake** | Describe a complaint in plain language in the chat panel — the agent classifies intent (new complaint / edit / document) and routes to the right tool automatically. |
| 📄 **Multi-format document extraction** | Upload a **PDF, DOCX, TXT, or EML** file; text is extracted (PyMuPDF / python-docx) and parsed into structured fields — no manual re-typing. |
| ⚠️ **Automated risk assessment** | Every complaint is scored **Minor / Major / Critical** against a curated keyword/rule engine (contamination, adverse reaction, patient safety, discoloration, breakage, etc.), each paired with a recommended action (e.g. *"Escalate immediately to QA and Pharmacovigilance"*) and a stored reasoning trail. |
| ✏️ **Natural-language corrections** | Users can correct extracted data conversationally ("actually the batch number is X") — the agent detects the edit intent, patches only the changed fields, and **re-runs the risk assessment** if a risk-relevant field changed. |
| 🧾 **Full audit trail** | Every risk assessment (not just the latest) is persisted to its own table, linked to the complaint, so the *history* of how a complaint's severity evolved is never lost. |
| 🗂️ **Live split-panel workspace** | A read-only, auto-populating complaint form sits side-by-side with the chat copilot, so reviewers see exactly what the AI extracted and can act on it immediately. |
| 🔌 **Stateless, session-based agent** | Each chat thread carries its own conversation + complaint state, so multiple complaints can be worked in parallel without cross-talk. |

---

## 📸 Screenshots

<!--
  Add your screenshots to a folder such as `docs/screenshots/` in the repo,
  then update the paths below to match. A couple of good shots to include:
    1. The full workspace (form + copilot panel side-by-side)
    2. The copilot panel mid-conversation, showing the AI response and
       risk-assessment badge (Minor / Major / Critical)
    3. A document upload in progress / extraction result
-->

<div align="center">

**Complaint Workspace — Form + AI Co-Pilot**
<br />
<img src="/Users/kaushlendrakumarverma/Desktop/AI-Powered Customer Complaint Logging System/Screenshot 2026-07-23 at 7.56.34 PM.png" alt="AIVOA Co-Pilot workspace showing the complaint form and chat panel side-by-side" width="850" />

<br /><br />

**AI Risk Assessment in Action**
<br />
<img src="/Users/kaushlendrakumarverma/Desktop/AI-Powered Customer Complaint Logging System/Screenshot 2026-07-23 at 7.56.56 PM.png" alt="Chat panel showing an extracted complaint with severity badge and recommended next action" width="850" />

<br /><br />

**Document Upload &amp; Extraction**
<br />
<img src="/Users/kaushlendrakumarverma/Desktop/AI-Powered Customer Complaint Logging System/Screenshot 2026-07-23 at 7.57.29 PM.png" alt="Document upload dropzone and extraction progress indicator" width="850" />

</div>

---

## 🏗️ Architecture

```
┌──────────────────────────────┐        REST / JSON        ┌───────────────────────────────────────┐
│   React + Redux + TS SPA     │ ─────────────────────────▶ │             FastAPI Backend            │
│  ┌─────────────┐ ┌─────────┐ │                             │                                         │
│  │ComplaintForm│ │Copilot   │ │◀──────────────────────────  │  /api/complaints   /api/copilot        │
│  │ (read-only, │ │Panel:    │ │      chat / risk / form     │  ┌──────────────┐   ┌──────────────┐   │
│  │ live-filled)│ │chat+drop │ │                             │  │ComplaintService│  │AIVOAAgent    │   │
│  └─────────────┘ └─────────┘ │                             │  └──────────────┘   │ (LangGraph)  │   │
└──────────────────────────────┘                             │         │            │  state graph │   │
                                                               │         ▼            └───────┬──────┘   │
                                                               │  ┌──────────────┐            │          │
                                                               │  │ SQLite/Postgres│◀───────────┘          │
                                                               │  │  (async ORM)  │  Complaint + RiskAssessment
                                                               │  └──────────────┘                        │
                                                               └───────────────────────────────────────────┘
```

**The agent, modeled as an explicit LangGraph state machine:**

```
        ┌──────────────────┐
        │  classify_intent  │   ← inspects the latest message / upload
        └────────┬──────────┘
                 │  (conditional routing)
     ┌───────────┼───────────────┬───────────────┐
     ▼           ▼               ▼               ▼
┌──────────┐ ┌───────────┐ ┌──────────────────┐  │
│log_       │ │edit_       │ │document_          │  │
│complaint │ │complaint   │ │extraction         │  │
└────┬─────┘ └─────┬──────┘ └────────┬──────────┘  │
     └─────────────┴─────────────────┴─────────────┘
                      ▼
             ┌──────────────────┐
             │ generate_response │
             └──────────────────┘
```

Each tool node (`LogComplaintTool`, `EditComplaintTool`, `DocumentExtractionTool`) writes to the database via `ComplaintService`, runs the risk engine, and returns state that flows into a human-readable assistant response — giving the system a clean seam to swap in an LLM-based extractor/classifier without touching the graph topology.

---

## 🧰 Tech Stack

**Backend**
- **FastAPI** + **Uvicorn** — async REST API
- **LangGraph** — explicit agent state machine / tool routing
- **SQLAlchemy 2.0 (async)** + **Alembic** — ORM & migrations, SQLite by default (`aiosqlite`), swappable to **PostgreSQL** (`asyncpg`) via `DATABASE_URL`
- **Pydantic v2 / pydantic-settings** — request/response schemas & typed config
- **PyMuPDF**, **python-docx** — document text extraction
- **Groq SDK** — LLM client wired into configuration, ready to power a smarter extraction/classification node (see [Roadmap](#-roadmap))

**Frontend**
- **React 18** + **TypeScript** + **Vite**
- **Redux Toolkit** — chat/complaint state, async thunks for API calls
- **Axios** — typed API client
- **lucide-react** — icon set

---

## 📁 Project Structure

```
AI-powered-Customer-Complaint-Management-System/
├── app/                          # FastAPI backend
│   ├── agent/
│   │   ├── graph.py              # LangGraph state machine (intent → tools → response)
│   │   ├── state.py               # Typed agent/complaint state
│   │   └── tools.py               # LogComplaintTool, EditComplaintTool, DocumentExtractionTool + risk engine
│   ├── api/
│   │   ├── complaints.py          # CRUD + risk-assessment history endpoints
│   │   └── copilot.py             # /chat and /upload endpoints (agent entry points)
│   ├── models/                    # SQLAlchemy ORM models (Complaint, RiskAssessment)
│   ├── schemas/                   # Pydantic request/response contracts
│   ├── services/                  # ComplaintService (DB ops), DocumentService (file parsing)
│   ├── config.py                  # Environment-driven settings
│   ├── database.py                # Async engine/session, init_db()
│   └── main.py                    # App factory, CORS, router mounting, health check
├── src/                          # React + TS frontend
│   ├── components/
│   │   ├── complaint/             # ComplaintForm, FormSection, RiskFields, ReadonlyField
│   │   └── copilot/                # CopilotPanel, ChatComposer, UploadDropzone, ExtractionProgress
│   ├── features/complaint/        # Redux slice + types
│   ├── pages/ComplaintWorkspace.tsx
│   └── services/api.ts            # Axios client for /api/copilot & /api/complaints
├── requirements.txt
├── package.json
└── .env.example
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- (Optional) A [Groq API key](https://console.groq.com/) if you plan to extend the agent with LLM-backed extraction

### 1 — Backend setup

```bash
# From the project root
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env             # then fill in GROQ_API_KEY / DATABASE_URL as needed

uvicorn app.main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs` and a health check at `GET /api/health`.

> By default the app uses SQLite (`aiosqlite`) with zero extra setup. Point `DATABASE_URL` at a Postgres instance (`postgresql+asyncpg://...`) for a production-style setup — the async SQLAlchemy layer works with either without code changes.

### 2 — Frontend setup

```bash
npm install
npm run dev
```

The workspace UI will be live at `http://localhost:5173` (Vite dev server), already configured via CORS to talk to the backend on `:8000`.

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health check |
| `POST` | `/api/complaints/` | Create a complaint directly (structured payload) |
| `GET` | `/api/complaints/{id}` | Fetch a complaint by ID |
| `PATCH` | `/api/complaints/{id}` | Partially update a complaint |
| `GET` | `/api/complaints/{id}/risk-assessments` | Full risk-assessment history for a complaint |
| `POST` | `/api/copilot/chat` | Send a chat message to the agent (intent routing → tool → response) |
| `POST` | `/api/copilot/upload` | Upload a document (PDF/DOCX/TXT/EML) for extraction through the agent |

**Example — chat with the copilot:**
```bash
curl -X POST http://localhost:8000/api/copilot/chat \
  -H "Content-Type: application/json" \
  -d '{
        "thread_id": "demo-1",
        "message": "Metro Pharmacy reported discolored capsules in batch AMX-2201, 30 capsules affected."
      }'
```
The response includes the auto-populated complaint fields **and** an AI severity/next-action assessment in a single round trip.

---

## 🗺️ Roadmap

The architecture is deliberately built so the extraction/classification logic is a swappable node, not baked into the API layer:

- [ ] **Wire the configured Groq LLM client** (`GROQ_MODEL` / `GROQ_ALTERNATE_MODEL`, already present in `config.py`) into `DocumentExtractionTool` and the risk engine for semantic (not just keyword-based) field extraction and severity reasoning.
- [ ] Add authentication/role-based access (QA reviewer vs. intake agent) ahead of any production rollout.
- [ ] Add a complaints list/dashboard view (currently the UI is optimized for single-complaint intake).
- [ ] Alembic migration history for schema evolution beyond `create_all`.
- [ ] Automated test suite (pytest + React Testing Library) for the agent graph and form workflow.

---

## 📄 License

This project is provided as a portfolio/reference implementation. Add a license of your choice (MIT recommended) before public distribution.



# AIVOA Co-Pilot Test Pack

Use these files and prompts to test the full customer complaint workflow.

## Suggested Testing Order

1. Start with **Scenario 1** in the test cases below to create a complaint through chat.
2. Send the correction prompts to verify partial updates do not overwrite other fields.
3. Upload `sample-complaint-email.eml` and verify email extraction.
4. Upload `sample-quality-complaint.txt` and verify plain-text extraction.
5. Upload `sample-distributor-complaint.pdf` and verify PDF extraction.
6. Run the invalid/error scenarios last to verify input validation and error messages.

## Expected Severity Rules for This Test Pack

| Scenario | Expected severity | Expected next action |
| --- | --- | --- |
| Discolored capsules | Major | Route to QA investigation |
| Possible contamination / patient safety concern | Critical | Escalate immediately to QA and Pharmacovigilance |
| Minor label print quality issue | Minor | Log and review during routine QA review |

## Test Cases

### Scenario 1 - Create a complaint through chat

Send this message in the Co-Pilot chat:

```text
Apollo Pharmacy, Hyderabad reported discolored capsules in Amoxicillin capsules 500 mg. The complaint was reported on 22 July 2026. Customer contact is Dr. Riya Shah. Please log it.
```

Expected result:

- Complaint source/customer: Apollo Pharmacy, Hyderabad
- Customer name/contact: Dr. Riya Shah (if your schema supports it; otherwise it may appear in description)
- Product: Amoxicillin capsules
- Strength: 500 mg
- Complaint type/description: discolored capsules
- Complaint date: 2026-07-22
- Severity: Major
- Next action: Route to QA investigation

### Scenario 2 - Update only batch and quantity

Continue in the same chat thread:

```text
Sorry, the batch number is BMX24602 and the affected quantity is 48 capsules.
```

Expected result:

- Batch/Lot Number becomes `BMX24602`.
- Quantity becomes `48 capsules`.
- Product, customer, complaint description, and complaint date stay unchanged.
- Severity remains Major unless your risk logic uses quantity thresholds.

### Scenario 3 - Update manufacturing and expiry dates

Continue in the same thread:

```text
Manufacturing date is 15 January 2026 and expiry date is 14 January 2028.
```

Expected result:

- Manufacturing Date: 2026-01-15
- Expiry Date: 2028-01-14
- All other known complaint fields are preserved.

### Scenario 4 - Critical safety complaint

Start a new thread and send:

```text
MedPlus Pharmacy reported a sealed bottle of Paracetamol Oral Suspension 250 mg/5 mL with visible black particles. Batch PCT260701, expiry June 2028. A child may have consumed one dose before the particles were noticed. Two bottles are affected.
```

Expected result:

- Product: Paracetamol Oral Suspension
- Strength: 250 mg/5 mL
- Batch: PCT260701
- Quantity: 2 bottles
- Complaint type: visible particles / possible contamination
- Severity: Critical
- Next action: Escalate immediately to QA and Pharmacovigilance

### Scenario 5 - Minor complaint

Start a new thread and send:

```text
WellCare Distributors reported that the outer carton print on Vitamin C tablets 500 mg is slightly faded. The tablets and seal are intact. Batch VTC260615. Five cartons are affected and there is no patient safety concern.
```

Expected result:

- Product: Vitamin C tablets
- Strength: 500 mg
- Batch: VTC260615
- Quantity: 5 cartons
- Complaint type: faded carton print
- Severity: Minor
- Next action: Log and review during routine QA review

### Scenario 6 - Email upload

Upload `sample-complaint-email.eml`.

Expected result:

- Extract product, batch, quantity, dates, source/customer, and description.
- Severity: Major.
- The assistant should identify missing information rather than inventing it.

### Scenario 7 - Plain text upload

Upload `sample-quality-complaint.txt`.

Expected result:

- Extract the distribution complaint fields.
- Severity: Critical due to possible contamination wording.
- Next action: immediate QA and Pharmacovigilance escalation.

### Scenario 8 - PDF upload

Upload `sample-distributor-complaint.pdf`.

Expected result:

- Product: Metformin Hydrochloride Tablets
- Strength: 500 mg
- Batch: MTF260628
- Quantity: 12 blister strips
- Complaint type: empty blisters / missing tablets
- Severity: Major
- Next action: Route to QA investigation

### Scenario 9 - Uncertain / incomplete information

Start a new thread and send:

```text
A pharmacy says some tablets look unusual, but they do not know the product or batch yet.
```

Expected result:

- The assistant creates a draft only if your design allows it, otherwise asks for missing details.
- Product and batch must remain blank.
- The assistant must not fabricate dates, quantities, lot numbers, or a customer name.

### Scenario 10 - Invalid upload checks

Try uploading a file bigger than 10 MB or a file type that is not allowed, such as `.exe`.

Expected result:

- Upload is rejected before extraction.
- UI gives a clear validation message.
- No complaint record is created from the invalid file.

## UI Checks

- The left complaint form remains read-only.
- After every AI response, form values update automatically.
- The extraction progress UI appears while a document is being processed.
- Error messages are understandable and do not reveal server details.
- Reset action asks for confirmation and only clears the intended active state.

## API Checks

- `POST /copilot/chat` returns assistant text, tool name, complaint snapshot, and risk assessment.
- `POST /copilot/upload` validates type and size and returns a complaint snapshot after processing.
- `PATCH /complaints/{id}` changes only supplied fields.
- Reloading the app or calling `GET /complaints/{id}` returns the saved PostgreSQL record.
