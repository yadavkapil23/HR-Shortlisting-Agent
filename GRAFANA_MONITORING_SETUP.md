# Grafana Monitoring Dashboard Setup

## Overview

This guide shows how to set up real-time monitoring and observability for your HR Resume & LinkedIn Shortlisting Agent using **Grafana** and **Prometheus**.

---

## Architecture

```
Agent (Python)
    ↓
Prometheus Client (metrics collection)
    ↓
Prometheus Server (scrapes metrics)
    ↓
Grafana (visualizes data)
```

---

## Prerequisites

- Docker & Docker Compose (recommended)
- Python 3.9+
- `prometheus-client` Python library

---

## Step 1: Install Prometheus Client

Add to `requirements.txt`:
```
prometheus-client==0.18.0
```

Then install:
```bash
pip install -r requirements.txt
```

---

## Step 2: Create Metrics in Your Agent

Create a new file `metrics.py` in your project:

```python
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time

# Counters (increment only)
llm_api_calls = Counter(
    'agent_llm_api_calls_total',
    'Total LLM API calls made',
    ['model', 'status']
)

resume_parsed = Counter(
    'agent_resumes_parsed_total',
    'Total resumes parsed',
    ['status']  # success, failed
)

scoring_completed = Counter(
    'agent_scoring_completed_total',
    'Total candidates scored',
    ['outcome']  # hired, rejected, review
)

overrides = Counter(
    'agent_score_overrides_total',
    'Total score overrides by HR',
    ['reason']
)

# Histograms (measure durations/values)
llm_response_time = Histogram(
    'agent_llm_response_seconds',
    'LLM API response time',
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0]
)

resume_parse_time = Histogram(
    'agent_resume_parse_seconds',
    'Time to parse a single resume',
    buckets=[0.1, 0.5, 1.0, 5.0, 10.0]
)

total_score = Histogram(
    'agent_candidate_score',
    'Candidate total score distribution',
    buckets=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
)

# Gauges (current values)
api_tokens_used = Gauge(
    'agent_api_tokens_used',
    'Total API tokens consumed this session',
    ['model']
)

estimated_cost = Gauge(
    'agent_estimated_cost_usd',
    'Estimated cost of API calls (USD)',
    ['model']
)

active_evaluations = Gauge(
    'agent_active_evaluations',
    'Currently evaluating number of candidates'
)

# Start Prometheus metrics server
def start_metrics_server(port=8000):
    start_http_server(port)
    print(f"✓ Prometheus metrics server running on http://localhost:{port}/metrics")
```

---

## Step 3: Integrate Metrics in Agent

Update your main agent code to use metrics:

```python
from metrics import (
    llm_api_calls, resume_parsed, scoring_completed, 
    llm_response_time, resume_parse_time, total_score,
    api_tokens_used, estimated_cost, active_evaluations,
    start_metrics_server
)
import time

def main():
    # Start metrics server
    start_metrics_server(port=8000)
    
    # Your agent code here
    pass

def parse_resume(resume_path):
    start_time = time.time()
    try:
        # Your parsing logic
        text = extract_text(resume_path)
        resume_parsed.labels(status='success').inc()
        
        duration = time.time() - start_time
        resume_parse_time.observe(duration)
        return text
    except Exception as e:
        resume_parsed.labels(status='failed').inc()
        raise

def call_llm(prompt, model="claude"):
    start_time = time.time()
    try:
        response = client.messages.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        
        duration = time.time() - start_time
        llm_api_calls.labels(model=model, status='success').inc()
        llm_response_time.observe(duration)
        
        # Track token usage
        tokens_used = response.usage.input_tokens + response.usage.output_tokens
        api_tokens_used.labels(model=model).set(tokens_used)
        
        # Estimate cost (example for Claude)
        cost = (response.usage.input_tokens * 0.003 + 
                response.usage.output_tokens * 0.015) / 1000
        estimated_cost.labels(model=model).set(cost)
        
        return response
    except Exception as e:
        llm_api_calls.labels(model=model, status='failed').inc()
        raise

def score_candidate(candidate_profile, jd_requirements):
    try:
        # Scoring logic
        total = calculate_score(candidate_profile, jd_requirements)
        total_score.observe(total)
        
        # Determine outcome
        if total >= 80:
            outcome = 'hired'
        elif total >= 60:
            outcome = 'review'
        else:
            outcome = 'rejected'
        
        scoring_completed.labels(outcome=outcome).inc()
        return total, outcome
    except Exception as e:
        raise

def apply_override(candidate_name, dimension, new_score, reason):
    overrides.labels(reason=reason).inc()
    # Your override logic
    pass

if __name__ == "__main__":
    main()
```

---

## Step 4: Docker Compose Setup

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: hr_agent_prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    networks:
      - hr_agent_network

  grafana:
    image: grafana/grafana:latest
    container_name: hr_agent_grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_USER=admin
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_INSTALL_PLUGINS=grafana-piechart-panel
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning
    depends_on:
      - prometheus
    networks:
      - hr_agent_network

volumes:
  prometheus_data:
  grafana_data:

networks:
  hr_agent_network:
    driver: bridge
```

---

## Step 5: Prometheus Configuration

Create `prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'hr_agent'
    static_configs:
      - targets: ['localhost:8000']  # Your agent's metrics port
    scrape_interval: 5s
```

---

## Step 6: Start Monitoring Stack

```bash
# Start Prometheus and Grafana
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

**Access:**
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (admin/admin)

---

## Step 7: Create Grafana Dashboard

### Login to Grafana
1. Visit `http://localhost:3000`
2. Login with `admin/admin`
3. Change password in settings

### Add Prometheus Data Source
1. Click **Configuration** → **Data Sources**
2. Click **Add data source**
3. Select **Prometheus**
4. URL: `http://prometheus:9090`
5. Click **Save & Test**

### Create Dashboard

**Create a new dashboard with these panels:**

#### Panel 1: API Call Rate
```
Metric: rate(agent_llm_api_calls_total[1m])
Title: "LLM API Calls per Second"
Type: Graph
```

#### Panel 2: Response Time (P95)
```
Metric: histogram_quantile(0.95, agent_llm_response_seconds_bucket)
Title: "P95 LLM Response Time"
Type: Graph
```

#### Panel 3: Total Tokens Used
```
Metric: agent_api_tokens_used
Title: "API Tokens Used"
Type: Gauge
```

#### Panel 4: Estimated Cost
```
Metric: agent_estimated_cost_usd
Title: "Estimated Cost (USD)"
Type: Gauge
```

#### Panel 5: Resume Parse Success Rate
```
Metric: rate(agent_resumes_parsed_total{status="success"}[5m]) / rate(agent_resumes_parsed_total[5m])
Title: "Resume Parse Success Rate"
Type: Gauge
```

#### Panel 6: Scoring Distribution
```
Metric: agent_candidate_score
Title: "Candidate Scores (Histogram)"
Type: Histogram
```

#### Panel 7: Score Outcomes
```
Metric: agent_scoring_completed_total
Title: "Scoring Outcomes"
Type: Pie Chart
```

#### Panel 8: Score Overrides
```
Metric: agent_score_overrides_total
Title: "HR Score Overrides by Reason"
Type: Bar Chart
```

---

## Step 8: Sample JSON Dashboard

Create `grafana_dashboard.json`:

```json
{
  "dashboard": {
    "title": "HR Resume Agent Monitoring",
    "description": "Real-time monitoring of candidate evaluation pipeline",
    "tags": ["hr", "agent", "ai"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "LLM API Calls per Minute",
        "targets": [{
          "expr": "rate(agent_llm_api_calls_total[1m])",
          "legendFormat": "{{status}}"
        }],
        "type": "timeseries"
      },
      {
        "id": 2,
        "title": "P95 Response Time (seconds)",
        "targets": [{
          "expr": "histogram_quantile(0.95, agent_llm_response_seconds_bucket)"
        }],
        "type": "timeseries"
      },
      {
        "id": 3,
        "title": "Total Tokens Used",
        "targets": [{
          "expr": "agent_api_tokens_used",
          "legendFormat": "{{model}}"
        }],
        "type": "gauge"
      },
      {
        "id": 4,
        "title": "Estimated Cost",
        "targets": [{
          "expr": "agent_estimated_cost_usd",
          "legendFormat": "{{model}}"
        }],
        "type": "gauge"
      }
    ]
  }
}
```

---

## Step 9: Run Your Agent

In a new terminal:

```bash
# Activate virtual environment
source venv/bin/activate

# Run agent (it will expose metrics on :8000)
python main.py --jd-path data/job_descriptions/sample_jd.txt \
               --resume-dir data/resumes/ \
               --dry-run false
```

Prometheus will automatically scrape metrics from `http://localhost:8000/metrics`

---

## Step 10: View Dashboard

Open **Grafana** → **Dashboards** → find "HR Resume Agent Monitoring"

You'll see:
- ✅ Real-time API call rates
- ✅ Response time trends
- ✅ Token usage
- ✅ Cost tracking
- ✅ Parse success rates
- ✅ Scoring distributions
- ✅ Override audit trail

---

## Cleanup

```bash
# Stop containers
docker-compose down

# Remove volumes (data)
docker-compose down -v
```

---

## Troubleshooting

### Prometheus can't scrape agent metrics
```bash
# Check if agent is running
curl http://localhost:8000/metrics

# Check Prometheus logs
docker-compose logs prometheus
```

### Grafana dashboard empty
- Verify Prometheus is scraping data: `http://localhost:9090/targets`
- Check metric names in Prometheus UI
- Wait 15-30 seconds for data to appear

### Docker permission issues
```bash
sudo usermod -aG docker $USER
# Log out and back in
```

---

## Metrics Summary

| Metric | Type | Purpose |
|--------|------|---------|
| `agent_llm_api_calls_total` | Counter | Total API calls |
| `agent_llm_response_seconds` | Histogram | Response time tracking |
| `agent_resumes_parsed_total` | Counter | Parse success/failure |
| `agent_scoring_completed_total` | Counter | Scoring outcomes |
| `agent_api_tokens_used` | Gauge | Token consumption |
| `agent_estimated_cost_usd` | Gauge | Cost tracking |
| `agent_candidate_score` | Histogram | Score distribution |
| `agent_score_overrides_total` | Counter | Human overrides |

---

## Next Steps

1. Deploy Grafana to production (optional)
2. Set up alerts on key metrics
3. Export dashboard JSON for version control
4. Add custom metrics for business logic
5. Create runbooks for alert responses

---

## References

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Dashboard Guide](https://grafana.com/docs/grafana/latest/dashboards/)
- [Python Prometheus Client](https://github.com/prometheus/client_python)

