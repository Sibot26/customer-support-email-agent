#!/usr/bin/env python
"""Test the FAISS knowledge base with sample queries.

Usage:
    python scripts/test_kb.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.services.knowledge_base import get_knowledge_base


def main():
    print("=" * 60)
    print("Testing FAISS Knowledge Base")
    print("=" * 60)

    kb = get_knowledge_base()

    # Sample queries
    test_queries = [
        "I was charged twice this month",
        "How do I request a refund?",
        "My application is running slowly",
        "I forgot my password",
        "When are invoices issued?",
    ]

    for query in test_queries:
        print(f"\n{'=' * 60}")
        print(f"Query: {query}")
        print(f"{'=' * 60}")

        results = kb.retrieve_with_scores(query, k=2)

        for i, (doc, score) in enumerate(results, 1):
            print(f"\n[Result {i}] (Similarity: {score:.4f})")
            print("-" * 40)
            # Print first 200 chars of doc
            preview = doc[:200] + "..." if len(doc) > 200 else doc
            print(preview)


if __name__ == "__main__":
    main()
