"""RAG Evaluation Framework."""

from typing import Dict, List, Set, Callable
from .metrics import RecallAtK, MRR, nDCG


class EvaluationDataset:
    """Small version-controlled evaluation dataset."""
    
    # Fixed evaluation queries with relevant chunk IDs
    EVAL_QUERIES = [
        {
            "id": "q0",
            "query": "What is machine learning?",
            "relevant_chunks": {"doc1_chunk0", "doc1_chunk1"},
        },
        {
            "id": "q1",
            "query": "How does neural networks work?",
            "relevant_chunks": {"doc2_chunk0", "doc2_chunk1"},
        },
        {
            "id": "q2",
            "query": "What is deep learning?",
            "relevant_chunks": {"doc3_chunk0", "doc3_chunk1"},
        },
        {
            "id": "q3",
            "query": "What is natural language processing?",
            "relevant_chunks": {"doc4_chunk0", "doc4_chunk1"},
        },
        {
            "id": "q4",
            "query": "How does machine learning differ from AI?",
            "relevant_chunks": {"doc5_chunk0", "doc5_chunk1"},
        },
    ]
    
    @classmethod
    def get_queries(cls) -> List[Dict]:
        """Get evaluation queries."""
        return cls.EVAL_QUERIES


class EvaluationFramework:
    """Evaluate RAG retrieval system."""
    
    def __init__(self, retriever):
        """Initialize with a retriever."""
        self.retriever = retriever
        self.results = {}
    
    def evaluate(self, k: int = 5) -> Dict:
        """Run evaluation and return metrics."""
        queries = EvaluationDataset.get_queries()
        
        recall_scores = []
        mrr_scores = []
        ndcg_scores = []
        
        for query_data in queries:
            query = query_data["query"]
            relevant_ids = query_data["relevant_chunks"]
            
            # Retrieve results
            results = self.retriever.search(query, top_k=k)
            retrieved_ids = [r["chunk_id"] for r in results]
            
            # Calculate metrics
            recall = RecallAtK.calculate(relevant_ids, retrieved_ids, k)
            mrr = MRR.calculate(relevant_ids, retrieved_ids)
            
            # For nDCG, create simple binary relevance scores
            relevance_scores = [1.0 if rid in relevant_ids else 0.0 for rid in retrieved_ids]
            ideal_scores = [1.0] * min(len(relevant_ids), k)
            ndcg = nDCG.calculate(relevance_scores, ideal_scores)
            
            recall_scores.append(recall)
            mrr_scores.append(mrr)
            ndcg_scores.append(ndcg)
        
        # Aggregate results
        results = {
            "recall_at_k": {
                "k": k,
                "scores": recall_scores,
                "mean": sum(recall_scores) / len(recall_scores) if recall_scores else 0.0,
            },
            "mrr": {
                "scores": mrr_scores,
                "mean": sum(mrr_scores) / len(mrr_scores) if mrr_scores else 0.0,
            },
            "ndcg": {
                "scores": ndcg_scores,
                "mean": sum(ndcg_scores) / len(ndcg_scores) if ndcg_scores else 0.0,
            },
        }
        
        self.results = results
        return results
    
    def get_results(self) -> Dict:
        """Get latest evaluation results."""
        return self.results


class RAGEvaluator:
    """RAG evaluator for batch evaluation."""
    
    def evaluate_retrieval_batch(self, retriever_fn: Callable, k: int = 5) -> Dict:
        """Evaluate retrieval on batch of queries."""
        queries = EvaluationDataset.get_queries()
        
        by_query = {}
        recall_at_k_scores = []
        mrr_scores = []
        ndcg_scores = []
        
        for query_data in queries:
            query = query_data["query"]
            relevant_ids = query_data["relevant_chunks"]
            
            # Call retriever function
            retrieved_ids = retriever_fn(query)
            
            # Ensure it's a list
            if not isinstance(retrieved_ids, list):
                retrieved_ids = [retrieved_ids]
            
            # Calculate metrics
            recall = RecallAtK.calculate(relevant_ids, retrieved_ids, k)
            mrr = MRR.calculate(relevant_ids, retrieved_ids)
            
            # Calculate nDCG
            relevance_scores = [1.0 if rid in relevant_ids else 0.0 for rid in retrieved_ids]
            ideal_scores = [1.0] * min(len(relevant_ids), k)
            ndcg = nDCG.calculate(relevance_scores, ideal_scores)
            
            recall_at_k_scores.append(recall)
            mrr_scores.append(mrr)
            ndcg_scores.append(ndcg)
            
            by_query[query_data["id"]] = {
                "recall@k": recall,
                "mrr": mrr,
                "ndcg@k": ndcg,
            }
        
        return {
            "aggregated": {
                "num_queries": len(queries),
                "recall@k_mean": sum(recall_at_k_scores) / len(recall_at_k_scores),
                "mrr_mean": sum(mrr_scores) / len(mrr_scores),
                "ndcg@k_mean": sum(ndcg_scores) / len(ndcg_scores),
            },
            "by_query": by_query,
        }
