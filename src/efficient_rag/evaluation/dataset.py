"""
Evaluation dataset and fixtures.
Small, version-controlled evaluation dataset for reproducible offline evaluation.
"""

from typing import List, Dict, Any
import json
from pathlib import Path


class EvaluationDataset:
    """Evaluation dataset with queries, relevant documents, and qrels."""
    
    def __init__(self, queries: List[Dict[str, Any]], qrels: Dict[str, List[str]]):
        """
        Initialize evaluation dataset.
        
        Args:
            queries: List of {query_id, text} dicts
            qrels: Dict mapping query_id -> list of relevant doc_ids
        """
        self.queries = {q["query_id"]: q["text"] for q in queries}
        self.qrels = qrels
    
    def __len__(self) -> int:
        return len(self.queries)
    
    def get_query(self, query_id: str) -> str:
        """Get query text by ID."""
        return self.queries.get(query_id, "")
    
    def get_relevant_docs(self, query_id: str) -> List[str]:
        """Get relevant documents for a query."""
        return self.qrels.get(query_id, [])


def get_default_evaluation_dataset() -> EvaluationDataset:
    """
    Get the default small evaluation dataset.
    
    This dataset contains 5 queries with known relevant chunks from
    sample documents used in the project documentation.
    """
    queries = [
        {"query_id": "q1", "text": "What is document chunking"},
        {"query_id": "q2", "text": "How does hybrid retrieval work"},
        {"query_id": "q3", "text": "Explain binary quantization"},
        {"query_id": "q4", "text": "What is the RAG pipeline"},
        {"query_id": "q5", "text": "How does Groq streaming function"},
    ]
    
    # Qrels: query -> list of relevant chunk IDs
    # These are deterministic based on the sample documents
    qrels = {
        "q1": ["doc1_chunk0", "doc1_chunk1"],
        "q2": ["doc2_chunk0", "doc2_chunk1", "doc2_chunk2"],
        "q3": ["doc3_chunk0", "doc3_chunk1"],
        "q4": ["doc4_chunk0", "doc4_chunk1", "doc4_chunk2"],
        "q5": ["doc5_chunk0", "doc5_chunk1"],
    }
    
    return EvaluationDataset(queries, qrels)


def load_evaluation_dataset(path: str = None) -> EvaluationDataset:
    """
    Load evaluation dataset from file or use default.
    
    Args:
        path: Optional path to JSON file with dataset
    
    Returns:
        EvaluationDataset instance
    """
    if path and Path(path).exists():
        with open(path) as f:
            data = json.load(f)
            return EvaluationDataset(data["queries"], data["qrels"])
    
    return get_default_evaluation_dataset()
