"""
Lightweight metrics collection for M7.7.
"""

import time
from threading import Lock
from typing import Dict, Optional


class MetricsCollector:
    """Collect and report metrics."""
    
    def __init__(self):
        self.lock = Lock()
        self.total_requests = 0
        self.total_errors = 0
        self.total_latency_ms = 0.0
        self.requests_by_endpoint: Dict[str, int] = {}
        self.errors_by_endpoint: Dict[str, int] = {}
        self.latencies: list = []  # Store recent latencies
        self.cache_hits = 0
        self.cache_misses = 0
    
    def record_request(self, endpoint: str) -> None:
        """Record a request."""
        with self.lock:
            self.total_requests += 1
            self.requests_by_endpoint[endpoint] = self.requests_by_endpoint.get(endpoint, 0) + 1
    
    def record_latency(self, latency_ms: float) -> None:
        """Record request latency."""
        with self.lock:
            self.total_latency_ms += latency_ms
            self.latencies.append(latency_ms)
            # Keep only last 100 latencies for percentile calculations
            if len(self.latencies) > 100:
                self.latencies.pop(0)
    
    def record_error(self, error_type: str) -> None:
        """Record an error."""
        with self.lock:
            self.total_errors += 1
            self.errors_by_endpoint[error_type] = self.errors_by_endpoint.get(error_type, 0) + 1
    
    def record_cache_hit(self) -> None:
        """Record a cache hit."""
        with self.lock:
            self.cache_hits += 1
    
    def record_cache_miss(self) -> None:
        """Record a cache miss."""
        with self.lock:
            self.cache_misses += 1
    
    def get_metrics(self) -> Dict:
        """Get current metrics as a dictionary."""
        with self.lock:
            avg_latency = self.total_latency_ms / self.total_requests if self.total_requests > 0 else 0.0
            error_rate = (self.total_errors / self.total_requests * 100) if self.total_requests > 0 else 0.0
            
            # Calculate percentiles
            latencies_sorted = sorted(self.latencies)
            latency_stats = {
                "p50": latencies_sorted[len(latencies_sorted) // 2] if latencies_sorted else 0,
                "p95": latencies_sorted[int(len(latencies_sorted) * 0.95)] if len(latencies_sorted) > 0 else 0,
                "p99": latencies_sorted[int(len(latencies_sorted) * 0.99)] if len(latencies_sorted) > 0 else 0,
            }
            
            return {
                "requests_total": self.total_requests,
                "errors_total": self.total_errors,
                "error_rate_percent": round(error_rate, 2),
                "average_latency_ms": round(avg_latency, 2),
                "latency_ms": latency_stats,
                "requests_by_endpoint": dict(self.requests_by_endpoint),
                "errors_by_endpoint": dict(self.errors_by_endpoint),
                "cache_hits": self.cache_hits,
                "cache_misses": self.cache_misses,
            }
    
    def reset(self) -> None:
        """Reset all metrics (for testing)."""
        with self.lock:
            self.total_requests = 0
            self.total_errors = 0
            self.total_latency_ms = 0.0
            self.requests_by_endpoint.clear()
            self.errors_by_endpoint.clear()
            self.latencies.clear()
            self.cache_hits = 0
            self.cache_misses = 0


# Global metrics instance
metrics = MetricsCollector()


def prometheus_format(metrics_data: Dict) -> str:
    """Format metrics in Prometheus text format."""
    lines = [
        "# HELP request_total Total number of requests",
        "# TYPE request_total counter",
        f"request_total {metrics_data['requests_total']}",
        "",
        "# HELP request_errors_total Total number of errors",
        "# TYPE request_errors_total counter",
        f"request_errors_total {metrics_data['errors_total']}",
        "",
        "# HELP request_latency_ms_avg Average request latency in milliseconds",
        "# TYPE request_latency_ms_avg gauge",
        f"request_latency_ms_avg {metrics_data['average_latency_ms']}",
        "",
        "# HELP error_rate_percent Error rate as percentage",
        "# TYPE error_rate_percent gauge",
        f"error_rate_percent {metrics_data['error_rate_percent']}",
        "",
        "# HELP cache_hits_total Total cache hits",
        "# TYPE cache_hits_total counter",
        f"cache_hits_total {metrics_data['cache_hits']}",
        "",
        "# HELP cache_misses_total Total cache misses",
        "# TYPE cache_misses_total counter",
        f"cache_misses_total {metrics_data['cache_misses']}",
    ]
    return "\n".join(lines)
