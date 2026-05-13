"""
Prometheus Metrics for HR Resume & LinkedIn Shortlisting Agent

This module exposes metrics for monitoring agent performance, API usage, and audit trail.
"""

from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time
import logging

logger = logging.getLogger(__name__)

# ============ COUNTERS ============
# Counters only increase; useful for tracking event counts

llm_api_calls = Counter(
    'agent_llm_api_calls_total',
    'Total LLM API calls made',
    ['model', 'status'],  # status: success, failed, timeout
    help='Count of API calls by model and status'
)

resumes_processed = Counter(
    'agent_resumes_processed_total',
    'Total resumes processed',
    ['status'],  # status: success, failed, skipped
    help='Total resumes attempted'
)

candidates_scored = Counter(
    'agent_candidates_scored_total',
    'Total candidates scored',
    ['recommendation'],  # recommendation: hire, review, reject
    help='Final scoring outcomes'
)

score_overrides = Counter(
    'agent_score_overrides_total',
    'Total score overrides by HR',
    ['reason'],
    help='Manual adjustments made by humans'
)

jd_parsed = Counter(
    'agent_jd_parsed_total',
    'Job descriptions parsed',
    ['status'],
    help='JD parsing success/failure'
)

# ============ HISTOGRAMS ============
# Histograms measure distributions of values over time

llm_response_time = Histogram(
    'agent_llm_response_seconds',
    'LLM API response time in seconds',
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0, 120.0],
    help='Time taken for LLM to respond'
)

resume_parse_time = Histogram(
    'agent_resume_parse_seconds',
    'Time to parse a single resume (seconds)',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
    help='Resume parsing latency'
)

candidate_total_score = Histogram(
    'agent_candidate_score',
    'Final candidate score distribution (0-100)',
    buckets=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
    help='Score buckets for outcome analysis'
)

scoring_latency = Histogram(
    'agent_scoring_latency_seconds',
    'Time to score one candidate (seconds)',
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0],
    help='Per-candidate scoring duration'
)

# ============ GAUGES ============
# Gauges can go up or down; useful for current values

api_tokens_used = Gauge(
    'agent_api_tokens_used',
    'Total API tokens consumed in this session',
    ['model'],
    help='Running total of tokens sent/received'
)

estimated_cost_usd = Gauge(
    'agent_estimated_cost_usd',
    'Estimated cost of API calls in USD',
    ['model'],
    help='Running cost estimate'
)

active_candidate_evaluations = Gauge(
    'agent_active_candidate_evaluations',
    'Number of candidates currently being evaluated',
    help='Concurrency gauge'
)

last_run_success = Gauge(
    'agent_last_run_success',
    'Binary: 1 if last run succeeded, 0 if failed',
    help='Health check: last run status'
)

last_run_timestamp = Gauge(
    'agent_last_run_timestamp_seconds',
    'Unix timestamp of last completed run',
    help='When the agent last finished'
)


# ============ HELPER FUNCTIONS ============

def start_metrics_server(port=8000):
    """
    Start the Prometheus metrics HTTP server.

    Args:
        port (int): Port to expose metrics on (default: 8000)

    Example:
        start_metrics_server(8000)
        # Metrics available at http://localhost:8000/metrics
    """
    try:
        start_http_server(port)
        logger.info(f"✓ Prometheus metrics server started on http://localhost:{port}/metrics")
    except Exception as e:
        logger.error(f"Failed to start metrics server: {e}")
        raise


def record_llm_call(model: str, duration: float, status: str = "success"):
    """
    Record a single LLM API call.

    Args:
        model (str): Model name (e.g., 'claude', 'gpt-4')
        duration (float): Response time in seconds
        status (str): 'success', 'failed', or 'timeout'
    """
    llm_api_calls.labels(model=model, status=status).inc()
    if status == "success":
        llm_response_time.observe(duration)


def record_resume_parse(duration: float, status: str = "success"):
    """
    Record a resume parsing event.

    Args:
        duration (float): Parse time in seconds
        status (str): 'success', 'failed', or 'skipped'
    """
    resumes_processed.labels(status=status).inc()
    if status == "success":
        resume_parse_time.observe(duration)


def record_candidate_scored(total_score: float, recommendation: str):
    """
    Record a completed candidate evaluation.

    Args:
        total_score (float): Final score (0-100)
        recommendation (str): 'hire', 'review', or 'reject'
    """
    candidates_scored.labels(recommendation=recommendation).inc()
    candidate_total_score.observe(total_score)


def record_score_override(reason: str):
    """
    Record an HR-made score adjustment.

    Args:
        reason (str): Why the score was overridden
    """
    score_overrides.labels(reason=reason).inc()


def set_token_usage(model: str, total_tokens: int):
    """
    Update token usage gauge.

    Args:
        model (str): Model name
        total_tokens (int): Total tokens consumed
    """
    api_tokens_used.labels(model=model).set(total_tokens)


def set_estimated_cost(model: str, cost_usd: float):
    """
    Update estimated cost gauge.

    Args:
        model (str): Model name
        cost_usd (float): Estimated cost in USD
    """
    estimated_cost_usd.labels(model=model).set(cost_usd)


def set_active_evaluations(count: int):
    """
    Update concurrent evaluations gauge.

    Args:
        count (int): Number of candidates being evaluated
    """
    active_candidate_evaluations.set(count)


def set_last_run_status(success: bool, timestamp: float = None):
    """
    Update last run status gauge.

    Args:
        success (bool): True if last run succeeded
        timestamp (float): Unix timestamp of run (optional, uses now if not provided)
    """
    import time as time_module
    last_run_success.set(1 if success else 0)
    if timestamp is None:
        timestamp = time_module.time()
    last_run_timestamp.set(timestamp)


# ============ CONTEXT MANAGERS ============

class MetricsTimer:
    """Context manager for measuring operation duration."""

    def __init__(self, histogram):
        self.histogram = histogram
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, *args):
        duration = time.time() - self.start_time
        self.histogram.observe(duration)


# ============ EXAMPLE USAGE ============

if __name__ == "__main__":
    """
    Quick test to verify metrics are working.
    Run with: python metrics.py
    Then visit: http://localhost:8000/metrics
    """

    # Start server
    start_metrics_server(8000)

    print("\n" + "="*50)
    print("Prometheus Metrics Server Running")
    print("="*50)
    print("\nMetrics available at: http://localhost:8000/metrics\n")

    # Simulate some activity
    import random

    print("Recording sample metrics...")

    # Record some LLM calls
    for i in range(5):
        record_llm_call("claude", random.uniform(0.5, 3.0), "success")

    # Record some resume parses
    for i in range(3):
        record_resume_parse(random.uniform(0.1, 2.0), "success")

    # Record some scored candidates
    for i in range(10):
        score = random.uniform(40, 95)
        recommendation = "hire" if score >= 80 else ("review" if score >= 60 else "reject")
        record_candidate_scored(score, recommendation)

    # Update gauges
    set_token_usage("claude", 15000)
    set_estimated_cost("claude", 0.45)
    set_active_evaluations(3)
    set_last_run_status(True)

    print("\n✓ Sample metrics recorded")
    print("\nTo view metrics, visit: http://localhost:8000/metrics")
    print("\nPress Ctrl+C to stop the server\n")

    try:
        # Keep server running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
