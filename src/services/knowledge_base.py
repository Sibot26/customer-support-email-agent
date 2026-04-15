"""Knowledge base using FAISS for similarity search and document retrieval."""

import os
from pathlib import Path
from typing import Optional

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from src.core.config import settings


class KnowledgeBase:
    def __init__(self, index_path: str = "knowledge_base/faiss_index"):
        self.index_path = index_path
        self.vectorstore: Optional[FAISS] = None
        self.embeddings = OpenAIEmbeddings(api_key=settings.openai_api_key)

    def load_or_create_index(self) -> FAISS:
        """Load existing FAISS index or create a new one."""
        if os.path.exists(self.index_path):
            print(f"Loading existing FAISS index from {self.index_path}")
            self.vectorstore = FAISS.load_local(
                self.index_path,
                self.embeddings,
                allow_dangerous_deserialization=True,
            )
        else:
            print("No index found. Create one using load_documents()")
            # Create an empty vectorstore
            sample_docs = [
                Document(page_content="Placeholder", metadata={"source": "init"}),
            ]
            self.vectorstore = FAISS.from_documents(sample_docs, self.embeddings)

        return self.vectorstore

    def load_documents(self, docs_directory: str = "knowledge_base/sample_docs"):
        """Load markdown/text files from directory and build FAISS index."""
        documents = []
        docs_path = Path(docs_directory)

        if not docs_path.exists():
            print(f"Warning: {docs_directory} not found")
            return

        # Read all markdown and text files
        for file_path in docs_path.glob("**/*.md"):
            print(f"Loading document: {file_path}")
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                documents.append(
                    Document(
                        page_content=content,
                        metadata={"source": str(file_path), "type": "markdown"},
                    )
                )

        for file_path in docs_path.glob("**/*.txt"):
            print(f"Loading document: {file_path}")
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                documents.append(
                    Document(
                        page_content=content,
                        metadata={"source": str(file_path), "type": "text"},
                    )
                )

        if not documents:
            print("No documents found to load")
            return

        # Split documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", " ", ""],
        )
        splits = text_splitter.split_documents(documents)
        print(f"Created {len(splits)} document chunks")

        # Create FAISS vectorstore
        self.vectorstore = FAISS.from_documents(splits, self.embeddings)
        print(f"FAISS index created with {len(splits)} vectors")

        # Save index
        os.makedirs(self.index_path, exist_ok=True)
        self.vectorstore.save_local(self.index_path)
        print(f"Index saved to {self.index_path}")

    def retrieve(self, query: str, k: int = 3) -> list[str]:
        """Search FAISS index and return top-k relevant document chunks."""
        if self.vectorstore is None:
            self.load_or_create_index()

        results = self.vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in results]

    def retrieve_with_scores(self, query: str, k: int = 3) -> list[tuple[str, float]]:
        """Search FAISS and return chunks with similarity scores."""
        if self.vectorstore is None:
            self.load_or_create_index()

        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return [(doc.page_content, score) for doc, score in results]


# Singleton instance
_kb_instance: Optional[KnowledgeBase] = None


def get_knowledge_base() -> KnowledgeBase:
    """Get or create the knowledge base singleton."""
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase()
        _kb_instance.load_or_create_index()
    return _kb_instance
