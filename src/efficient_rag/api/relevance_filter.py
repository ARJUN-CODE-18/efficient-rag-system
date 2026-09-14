"""Relevance filtering for M7.9."""

from typing import List, Dict, Optional


class RelevanceFilter:
    """Filter retrieval results by relevance threshold."""
    
    def __init__(
        self,
        min_relevance_score: float = 0.5,
        fallback_behavior: str = "include"
    ):
        """
        Initialize relevance filter.
        
        Args:
            min_relevance_score: Minimum fusion_score to include (0.0 = disabled)
            fallback_behavior: 
                - "include": return top result if all filtered
                - "threshold": return empty list if all filtered (strict mode)
        """
        self.min_relevance_score = min_relevance_score
        self.fallback_behavior = fallback_behavior
    
    def filter_results(self, results: List[Dict]) -> List[Dict]:
        """
        Filter results by relevance threshold.
        
        Args:
            results: List of retrieval results with fusion_score
        
        Returns:
            Filtered results (or fallback)
        """
        if self.min_relevance_score <= 0.0:
            # Filtering disabled
            return results
        
        # Filter by threshold
        filtered = [
            r for r in results
            if r.get("fusion_score", 0.0) >= self.min_relevance_score
        ]
        
        # Handle empty results
        if not filtered:
            if self.fallback_behavior == "include" and results:
                # Return top result as fallback
                return [results[0]]
            else:
                # Strict mode: return empty
                return []
        
        return filtered
