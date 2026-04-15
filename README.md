# Customer Support Email Agent

A LangGraph-powered agent that classifies incoming customer support emails, retrieves relevant knowledge-base context, and drafts professional replies — exposed via a FastAPI REST API.

---

## Tech Stack

| Layer | Library |
|---|---|
| API | FastAPI + Uvicorn |
| Agent orchestration | LangGraph |
| LLM chains | LangChain + LangChain-OpenAI |
| Data validation | Pydantic v2 |
| Language | Python 3.12 |

---

## Project Structure

```
customer-support-email-agent/
├── main.py                        # App entry point
├── requirements.txt
├── .env.example
│
├── src/
│   ├── api/
│   │   ├── main.py                # FastAPI app + router registration
│   │   └── routes/
│   │       └── email.py           # POST /api/v1/email/process
│   │
│   ├── graph/
│   │   └── agent.py               # StateGraph: full workflow orchestration
│   │
│   ├── nodes/                     # One file per LangGraph node
│   │   ├── classifier.py          # Step 1: Classify category + priority
│   │   ├── retriever.py           # Step 2: Fetch knowledge-base context
│   │   ├── responder.py           # Step 3: Draft email reply
│   │   ├── reviewer.py            # Step 4: Human-review gate
│   │   ├── sender.py              # Step 5: Send final reply
│   │   └── scheduler.py           # Step 6: Schedule follow-ups
│   │
│   ├── services/
│   │   ├── agent_service.py       # Main orchestration: invoke graph
│   │   ├── email_sender.py        # Email delivery (SMTP/SendGrid/SES)
│   │   ├── task_scheduler.py      # Follow-up scheduling (Celery/APScheduler)
│   │   └── knowledge_base.py      # FAISS vector store manager
│   │
│   ├── db/                        # Database layer
│   │   ├── database.py            # SQLite initialization
│   │   └── repository.py          # CRUD operations for emails
│   │
│   ├── prompts/
│   │   └── templates.py           # LLM prompt templates
│   │
│   ├── schemas/
│   │   ├── email.py               # IncomingEmail, EmailResponse, enums
│   │   └── state.py               # AgentState (TypedDict for LangGraph)
│   │
│   ├── core/
│   │   ├── config.py              # Settings via pydantic-settings + .env
│   │   └── llm.py                 # Cached ChatOpenAI instance
│   │
│   └── utils/
│       └── helpers.py             # Misc utilities (e.g. ID generation)
│
├── knowledge_base/
│   ├── sample_docs/               # Source documents for FAISS indexing
│   │   ├── refunds.md
│   │   ├── billing.md
│   │   ├── technical_support.md
│   │   └── account_management.md
│   └── faiss_index/               # Generated FAISS index (after build_kb.py)
│       ├── index.faiss
│       └── index.pkl
│
├── scripts/
│   ├── build_kb.py              # Initialize FAISS index from documents
│   └── test_kb.py               # Test retrieval with sample queries
│
├── static/                       # Web UI (served by FastAPI)
│   ├── index.html               # Mock email tester page
│   ├── inbox.html               # Inbox viewer page
│   ├── css/
│   │   └── style.css            # Unified styles for both pages
│   └── js/
│       ├── app.js               # Tester page logic (form submission, templates)
│       └── inbox.js             # Inbox page logic (list, details, deletion)
│
├── data/                         # Database and runtime files
│   └── emails.db                # SQLite database (created automatically)
│
└── tests/
    ├── test_api.py
    ├── test_graph.py
    ├── test_schemas.py
    └── test_knowledge_base.py
```

---

## Complete Workflow

```
┌─ Reads incoming customer emails
│
├─ Classify intent
│  └─ LLM determines category (billing, technical, etc.) and priority
│
├─ Search required documents
│  └─ Retrieves relevant info from knowledge base
│
├─ Draft appropriate response
│  └─ LLM generates contextual reply
│
├─ Human review (conditional)
│  ├─ If urgent/complaint → flagged for manual review → END (pending)
│  └─ Otherwise → auto-send
│
├─ Send final reply to customer
│  └─ Email delivery (SMTP/SendGrid/SES)
│
├─ Schedule follow-ups
│  └─ Creates reminders/tasks (e.g., refund verification after 7 days)
│
└─ END
```

## Agent Graph (LangGraph)

```
          START
            │
            ▼
        ┌─────────┐
        │ classify│  ← Category + Priority
        └────┬────┘
             │
             ▼
        ┌─────────┐
        │retrieve │  ← Knowledge base search
        └────┬────┘
             │
             ▼
        ┌─────────┐
        │ respond │  ← Draft reply (LLM)
        └────┬────┘
             │
             ▼
        ┌─────────┐
        │ review  │  ← Check if needs human review
        └────┬────┘
             │
          [decision]
           /       \
      urgent?      auto-send?
        │              │
        ▼              ▼
      END         ┌────────┐
   (pending)      │  send  │  ← Email delivery
                  └────┬───┘
                       │
                       ▼
                  ┌──────────┐
                  │scheduler │ ← Schedule follow-ups
                  └────┬─────┘
                       │
                       ▼
                      END
```

---

## Getting Started

### 1. Prerequisites

- Python 3.12
- An OpenAI API key

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Or with `uv`:
```bash
uv venv --python 3.12
source .venv/bin/activate        # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY
```

### 4. Build the Knowledge Base

Before running the agent, build the FAISS index from sample documents:

```bash
python scripts/build_kb.py
```

This will:
- Load all markdown files from `knowledge_base/sample_docs/`
- Split documents into chunks (500 chars, 50 char overlap)
- Create embeddings using OpenAI API
- Build and save FAISS index to `knowledge_base/faiss_index/`

To test retrieval:
```bash
python scripts/test_kb.py
```

### 5. Run the server

```bash
python main.py
# or
uvicorn src.api.main:app --reload
```

### 6. Access the Web UI

Once the server is running, open your browser:

- **Mock Email Tester**: http://localhost:8000/
  - Fill a custom email form or use quick templates
  - See instant agent response (category, priority, draft reply, reasoning)

- **Inbox**: http://localhost:8000/inbox.html
  - View all processed emails
  - See full email details + agent output
  - Delete emails from history

- **API Docs**: http://localhost:8000/docs
  - Swagger UI for all endpoints

### 7. Run tests

```bash
pytest tests/
```

---

## API

### `POST /api/v1/email/process`

**Request body**
```json
{
  "sender": "customer@example.com",
  "subject": "I was charged twice",
  "body": "Hello, I noticed two charges on my account this month..."
}
```

**Response**
```json
{
  "message_id": null,
  "category": "billing",
  "priority": "high",
  "draft_response": "Dear customer, thank you for reaching out...",
  "requires_human_review": false,
  "reasoning": "Duplicate charge complaint — billing category."
}
```

---

## Testing & UI

### 🧪 Mock Email Tester (`/`)

A web-based interface to test the agent with mock emails:

**Features:**
- **Custom email form** — Enter sender, subject, body
- **5 quick templates** — Pre-filled examples (billing, refund, technical, complaint, general)
- **Live response display**:
  - Category badge (billing, technical, refund, complaint, general, unknown)
  - Priority badge (low, medium, high, urgent)
  - Draft response (LLM-generated)
  - Agent reasoning
  - Human review flag

**Workflow:**
1. Click a template or fill form manually
2. Click "Process Email"
3. Instant response from agent
4. Response automatically saved to inbox

### 📬 Inbox (`/inbox.html`)

View all processed emails with full agent outputs:

**Features:**
- **Email list** (left panel):
  - Sorted by newest first
  - Shows sender, subject, category, priority, timestamp
  - Click to view details

- **Email detail** (right panel):
  - Full email headers (from, date, message ID)
  - Email body
  - Full agent output:
    - Category + Priority
    - Draft response
    - Reasoning
    - Retrieved context (if available)
    - Review requirement flag
  - Delete email button

**Database:**
- All emails and agent outputs stored in SQLite (`data/emails.db`)
- Auto-refreshes every 10 seconds
- Persists across server restarts

---

## Knowledge Base (FAISS Vector Database)

The agent uses **FAISS** (Facebook AI Similarity Search) for semantic document retrieval. When an email arrives, the retriever node searches the knowledge base to find relevant documentation.

### Architecture

```
Email Query
    │
    ▼
Create embedding (OpenAI)
    │
    ▼
FAISS similarity search (cosine distance)
    │
    ▼
Top-3 relevant documents
    │
    ▼
Injected into LLM context for response generation
```

### Sample Documents

Pre-loaded documents cover:
- **Refunds**: Policy, eligibility, timeline, special cases
- **Billing**: Invoicing, payments, subscription management, disputes
- **Technical Support**: System requirements, troubleshooting, API docs, SLA
- **Account Management**: Profile, 2FA, subscriptions, privacy, quotas

### Building the Index

```bash
# Load documents and build FAISS index
python scripts/build_kb.py
```

**Parameters:**
- Chunk size: 500 characters
- Chunk overlap: 50 characters
- Embeddings: OpenAI API (text-embedding-3-small)
- Distance metric: Cosine similarity

### Adding Custom Documents

1. Create `.md` or `.txt` files in `knowledge_base/sample_docs/`
2. Run `python scripts/build_kb.py` to rebuild the index
3. FAISS will automatically index new documents

### Testing Retrieval

```bash
python scripts/test_kb.py
```

Example queries tested:
- "I was charged twice this month" → Returns billing + duplicate charge docs
- "How do I request a refund?" → Returns refund policy docs
- "My application is running slowly" → Returns technical troubleshooting docs

### Performance Notes

- **First query**: ~2-3 seconds (OpenAI API call for embeddings)
- **Subsequent queries**: <100ms (cached embeddings + FAISS lookup)
- **Index size**: ~2MB on disk for 4 sample documents
- **Scalability**: FAISS can handle millions of vectors efficiently
