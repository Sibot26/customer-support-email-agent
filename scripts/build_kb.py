#!/usr/bin/env python
"""Initialize and build the FAISS knowledge base from documents.

Usage:
    python scripts/build_kb.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.services.knowledge_base import KnowledgeBase


def main():
    print("=" * 60)
    print("Building FAISS Knowledge Base")
    print("=" * 60)

    kb = KnowledgeBase()

    print("\n[1/2] Loading documents from knowledge_base/sample_docs/...")
    kb.load_documents()

    print("\n[2/2] Building FAISS index...")
    kb.load_or_create_index()

    print("\n" + "=" * 60)
    print("✓ Knowledge base built successfully!")
    print("=" * 60)
    print(f"\nIndex saved at: {kb.index_path}")
    print("\nYou can now use it in the agent workflow.")


if __name__ == "__main__":
    main()
