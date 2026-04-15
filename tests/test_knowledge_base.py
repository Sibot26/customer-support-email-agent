import pytest

from src.services.knowledge_base import KnowledgeBase


@pytest.fixture
def kb():
    """Create a knowledge base instance for testing."""
    return KnowledgeBase()


def test_kb_initialization(kb):
    """Test knowledge base can be initialized."""
    assert kb is not None
    assert kb.index_path == "knowledge_base/faiss_index"


def test_kb_load_or_create_index(kb):
    """Test loading or creating FAISS index."""
    vectorstore = kb.load_or_create_index()
    assert vectorstore is not None
    assert kb.vectorstore is not None


@pytest.mark.asyncio
async def test_kb_retrieve(kb):
    """Test retrieval from knowledge base."""
    kb.load_or_create_index()

    query = "refund policy"
    results = kb.retrieve(query, k=2)

    # Should return list of document strings
    assert isinstance(results, list)
    assert len(results) > 0


@pytest.mark.asyncio
async def test_kb_retrieve_with_scores(kb):
    """Test retrieval with similarity scores."""
    kb.load_or_create_index()

    query = "billing invoice"
    results = kb.retrieve_with_scores(query, k=2)

    assert isinstance(results, list)
    assert all(isinstance(doc, str) and isinstance(score, float) for doc, score in results)
