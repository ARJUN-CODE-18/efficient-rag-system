"""Evaluation metrics for RAG system."""

import math
from typing import List, Set


class RecallAtK:
    """Recall@K metric: fraction of relevant items in top K results."""
    
    @staticmethod
    def calculate(relevant_ids: Set[str], retrieved_ids: List[str], k: int = 5) -> float:
        """
        Args:
            relevant_ids: Set of IDs that are relevant
            retrieved_ids: List of retrieved IDs (ordered by rank)
            k: Number of top results to consider
        
        Returns:
            Recall@K as a float between 0 and 1
        """
        if not relevant_ids:
            return 0.0
        
        top_k = retrieved_ids[:k]
        retrieved_relevant = len(set(top_k) & relevant_ids)
        return retrieved_relevant / len(relevant_ids)


class MRR:
    """Mean Reciprocal Rank: average of 1/rank for first relevant item."""
    
    @staticmethod
    def calculate(relevant_ids: Set[str], retrieved_ids: List[str]) -> float:
        """
        Args:
            relevant_ids: Set of IDs that are relevant
            retrieved_ids: List of retrieved IDs (ordered by rank)
        
        Returns:
            MRR as a float between 0 and 1
        """
        if not relevant_ids:
            return 0.0
        
        for rank, item_id in enumerate(retrieved_ids, 1):
            if item_id in relevant_ids:
                return 1.0 / rank
        
        return 0.0  # No relevant items found


class nDCG:
    """Normalized Discounted Cumulative Gain."""
    
    @staticmethod
    def calculate(relevance_scores: List[float], ideal_scores: List[float]) -> float:
        """
        Args:
            relevance_scores: List of relevance scores for retrieved items
            ideal_scores: List of ideal relevance scores (sorted descending)
        
        Returns:
            nDCG as a float between 0 and 1
        """
        dcg = nDCG._calculate_dcg(relevance_scores)
        idcg = nDCG._calculate_dcg(ideal_scores)
        
        if idcg == 0:
            return 0.0
        
        return dcg / idcg
    
    @staticmethod
    def _calculate_dcg(scores: List[float]) -> float:
        """Calculate Discounted Cumulative Gain."""
        dcg = 0.0
        for rank, score in enumerate(scores, 1):
            dcg += score / math.log2(rank + 1)
        return dcg
