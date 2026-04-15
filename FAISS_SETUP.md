# FAISS Knowledge Base Setup Guide

This document explains how the FAISS vector database is integrated into the Customer Support Email Agent.

## Overview

**FAISS** (Facebook AI Similarity Search) is used to store and retrieve documents semantically. When an email arrives, the agent:

1. Converts the email query into embeddings (OpenAI API)
2. Searches FAISS for the most similar documents
3. Passes these documents as context to the LLM for response generation

## Architecture

### Components

```
Knowledge Base Layer
├── Documents (markdown/text files)
│   └── knowledge_base/sample_docs/
│
├── Embeddings (OpenAI text-embedding-3-small)
│   └── Every document chunk gets a vector representation
│
└── FAISS Index
    └── knowledge_base/faiss_index/
        ├── index.faiss (binary vector index)
        └── index.pkl (metadata)
```

### Workflow

```
Incoming Email
    ↓
Classifier Node (LLM classifies category/priority)
    ↓
Retriever Node (FAISS search)
    ├─ Build query: email subject + body
    ├─ Create embedding: OpenAI API
    ├─ Search FAISS: cosine similarity
    └─ Return top-3 document chunks
    ↓
Responder Node (LLM generates response using context)
    ├─ Category, Priority, Email, Documents
    ├─ Invoke ChatOpenAI with context injection
    └─ Generate draft response
    ↓
Rest of workflow...
```

## Setup Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

Key packages:
- `faiss-cpu>=1.7.0` — Vector search library
- `langchain-community>=0.0.0` — LangChain FAISS integration
- `langchain-openai>=0.1.0` — OpenAI embeddings

### Step 2: Configure Environment

```bash
cp .env.example .env
# Set OPENAI_API_KEY in .env
```

### Step 3: Prepare Documents

Add or edit markdown files in `knowledge_base/sample_docs/`:
- `refunds.md` — Refund policy
- `billing.md` — Billing & invoicing
- `technical_support.md` — Troubleshooting & technical docs
- `account_management.md` — Account features & settings

### Step 4: Build FAISS Index

```bash
python scripts/build_kb.py
```

**What happens:**
1. Reads all `.md` and `.txt` files from `knowledge_base/sample_docs/`
2. Splits into chunks: 500 characters with 50-character overlap
3. Calls OpenAI API to create embeddings for each chunk
4. Builds FAISS index from embeddings
5. Saves index to `knowledge_base/faiss_index/`

**Output:**
```
Building FAISS Knowledge Base
============================================================
[1/2] Loading documents from knowledge_base/sample_docs/...
Loading document: knowledge_base/sample_docs/refunds.md
Loading document: knowledge_base/sample_docs/billing.md
...
Created 45 document chunks
FAISS index created with 45 vectors
Index saved to knowledge_base/faiss_index

============================================================
✓ Knowledge base built successfully!
============================================================
```

### Step 5: Test Retrieval

```bash
python scripts/test_kb.py
```

**Example output:**
```
============================================================
Testing FAISS Knowledge Base
============================================================

============================================================
Query: I was charged twice this month
============================================================

[Result 1] (Similarity: 0.8234)
----------------------------------------
## Duplicate Charges
If you notice duplicate charges:
1. Check your bank statement for clarification
2. Contact billing within 48 hours
3. Provide invoice numbers or transaction IDs
4. We will issue a credit within 3-5 business days
...
```

## Configuration

### Chunk Size & Overlap

In `src/services/knowledge_base.py`:

```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,      # Characters per chunk
    chunk_overlap=50,    # Overlapping characters
    separators=["\n\n", "\n", " ", ""],  # Splitting order
)
```

Adjust based on:
- **Smaller chunks**: Better for specific queries, more vectors
- **Larger chunks**: More context, fewer vectors
- **Overlap**: Prevents splitting important information

### Retrieval Parameters

In nodes/retriever.py:

```python
relevant_docs = kb.retrieve(query, k=3)  # Top-3 similar documents
```

Adjust `k` based on:
- `k=1` — Minimal context, faster, might miss nuances
- `k=3` — Balanced (default)
- `k=5` — More context, slower, potential token limit issues

### Embeddings Model

In `src/services/knowledge_base.py`:

```python
self.embeddings = OpenAIEmbeddings(api_key=settings.openai_api_key)
```

Currently uses `text-embedding-3-small` (default). Other options:
- `text-embedding-3-small` — Faster, cheaper (1536 dimensions)
- `text-embedding-3-large` — More accurate (3072 dimensions)
- `text-embedding-ada-002` — Legacy

## Performance

### Time Complexity

- **Index building**: ~2-5 seconds per document (depends on OpenAI API)
- **First query**: ~1-2 seconds (embedding call)
- **Subsequent queries**: <100ms (cached embeddings + FAISS lookup)

### Space Complexity

- **Index size**: ~500MB per 1 million vectors
- **Current setup**: ~2MB for 45 vectors from 4 documents

### Scalability

FAISS can efficiently handle:
- Millions of vectors
- Real-time queries
- CPU and GPU acceleration (faiss-gpu available)

## Adding New Documents

### Manual Method

1. Create a new `.md` or `.txt` file in `knowledge_base/sample_docs/`
2. Run `python scripts/build_kb.py` to rebuild the index
3. Test with `python scripts/test_kb.py`

### Programmatic Method

```python
from src.services.knowledge_base import get_knowledge_base
from langchain.schema import Document

kb = get_knowledge_base()

# Add new document
new_doc = Document(
    page_content="Your document content here",
    metadata={"source": "custom", "type": "markdown"}
)

# Rebuild index with new document
kb.load_documents()  # This re-indexes everything
```

## Troubleshooting

### Issue: "No relevant documentation found"

**Cause**: Query doesn't match any documents well.

**Solution**:
- Check document content matches queries
- Lower similarity threshold (modify KnowledgeBase class)
- Test query with `test_kb.py`

### Issue: OpenAI API rate limit

**Cause**: Too many embedding requests.

**Solution**:
- Batch embedding requests
- Use smaller document chunks
- Cache embeddings locally

### Issue: FAISS index not found

**Cause**: `build_kb.py` hasn't been run.

**Solution**:
```bash
python scripts/build_kb.py
```

### Issue: Memory error with large documents

**Cause**: Loading all documents at once exceeds RAM.

**Solution**:
- Process documents in batches
- Increase chunk_overlap parameter
- Use FAISS GPU version (faiss-gpu)

## API Integration

The retriever node is automatically invoked in the workflow:

```python
# In src/graph/agent.py
from src.nodes.retriever import retrieve_context

graph.add_node("retrieve", retrieve_context)
graph.add_edge("classify", "retrieve")
```

When processing email:
```python
state = {
    "email": incoming_email,
    # ... other fields
}

# retrieve_context is called automatically
# state["context"] is populated with relevant docs
```

## Advanced: Custom Vectorstores

To use a different vector database (Pinecone, Weaviate, Chroma):

1. Replace `KnowledgeBase` implementation
2. Update `src/services/knowledge_base.py`
3. Keep the same interface for `retrieve()` method

Example with Pinecone:
```python
from langchain.vectorstores import Pinecone

# Replace FAISS with Pinecone
vectorstore = Pinecone.from_documents(docs, embeddings)
```

## References

- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [LangChain Vector Stores](https://python.langchain.com/docs/modules/data_connection/vectorstores/)
- [OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings)
