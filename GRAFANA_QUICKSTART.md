# Grafana Monitoring - Quick Start (5 minutes)

## TL;DR - Get Grafana Running in 2 Commands

```bash
# 1. Start Docker containers
docker-compose up -d

# 2. Visit Grafana
# http://localhost:3000
# Login: admin / admin123
```

---

## Step-by-Step

### 1. **Ensure Docker is Installed**
```bash
docker --version
docker-compose --version
```

### 2. **Copy Config Files to Your Project**

Your project structure should look like:
```
hr-resume-agent/
├── docker-compose.yml          (✓ copied)
├── prometheus.yml              (✓ copied)
├── metrics.py                  (✓ copied)
├── requirements.txt            (✓ updated)
├── main.py
├── data/
│   ├── job_descriptions/
│   ├── resumes/
│   └── output/
└── venv/
```

### 3. **Update requirements.txt**

Make sure `prometheus-client` is included:
```bash
pip install -r requirements.txt
```

### 4. **Import Metrics in Your Agent**

In your `main.py`:
```python
from metrics import (
    start_metrics_server,
    record_llm_call,
    record_resume_parse,
    record_candidate_scored,
    set_token_usage,
    set_estimated_cost,
    set_active_evaluations,
    set_last_run_status
)

def main():
    # START METRICS SERVER (before anything else)
    start_metrics_server(port=8000)
    
    # Your agent code here
    # ...
    
    # When calling LLM:
    # record_llm_call("claude", response_time, "success")
    
    # When parsing resume:
    # record_resume_parse(parse_duration, "success")
    
    # When scoring candidate:
    # record_candidate_scored(total_score, "hire")

if __name__ == "__main__":
    main()
```

### 5. **Start the Monitoring Stack**

```bash
# In project root directory
docker-compose up -d

# Verify containers are running
docker-compose ps

# Check logs (if needed)
docker-compose logs -f
```

### 6. **Access Grafana**

Open your browser and go to:
```
http://localhost:3000
```

**Login:**
- Username: `admin`
- Password: `admin123`

### 7. **Run Your Agent**

In a **separate terminal**:
```bash
source venv/bin/activate
python main.py --jd-path data/job_descriptions/sample_jd.txt \
               --resume-dir data/resumes/ \
               --dry-run false
```

### 8. **View Metrics in Grafana**

**Check Prometheus first (data collection):**
```
http://localhost:9090
```
- Click **Status** → **Targets**
- Should see `hr_agent` target as **UP** (green)

**In Grafana:**
1. Click **Configuration** (gear icon) → **Data Sources**
2. Should already have **Prometheus** configured
3. Click **Dashboards** → **HR Resume Agent Monitoring** (if you created one)

---

## Create Your First Dashboard (Manual)

### Quick Dashboard Setup:

1. In Grafana, click **+** (top left) → **Dashboard**
2. Click **Add new panel**

### Panel 1: API Calls Per Minute
- **Title:** API Calls/Min
- **Data source:** Prometheus
- **Metric query:**
  ```
  rate(agent_llm_api_calls_total[1m])
  ```
- **Visualization:** Graph
- Click **Save**

### Panel 2: Response Time
- **Title:** Avg Response Time
- **Metric query:**
  ```
  rate(agent_llm_response_seconds_sum[1m]) / rate(agent_llm_response_seconds_count[1m])
  ```
- **Visualization:** Stat (shows single value)

### Panel 3: Tokens Used
- **Title:** API Tokens
- **Metric query:**
  ```
  agent_api_tokens_used
  ```
- **Visualization:** Gauge

### Panel 4: Cost
- **Title:** Estimated Cost
- **Metric query:**
  ```
  agent_estimated_cost_usd
  ```
- **Visualization:** Gauge

### Panel 5: Score Distribution
- **Title:** Candidate Scores
- **Metric query:**
  ```
  histogram_quantile(0.95, agent_candidate_score_bucket)
  ```
- **Visualization:** Graph

Save dashboard as "HR Resume Agent Monitoring"

---

## What You're Tracking

| Dashboard Panel | What It Shows | Why It Matters |
|---|---|---|
| **API Calls/Min** | How often we call LLM | Cost optimization |
| **Response Time** | LLM latency (seconds) | Performance monitoring |
| **Tokens Used** | Total API tokens | Cost tracking |
| **Estimated Cost** | $ spent on APIs | Budget management |
| **Resume Parse Rate** | Success % of parsing | Data quality |
| **Candidate Scores** | Distribution of scores | Outcome analysis |
| **Score Overrides** | HR adjustments | Audit trail |

---

## Troubleshooting

### "Connection refused" when accessing http://localhost:3000
```bash
# Check if containers are running
docker-compose ps

# If not running, start them:
docker-compose up -d

# Check logs
docker-compose logs grafana
```

### "No data" in Prometheus
```bash
# 1. Check if agent is running on port 8000
curl http://localhost:8000/metrics

# 2. Verify Prometheus config
cat prometheus.yml

# 3. Check Prometheus targets
# Visit: http://localhost:9090/targets
# Should show "hr_agent" as UP (green)
```

### Grafana metrics don't appear
```bash
# 1. Wait 15 seconds for Prometheus to scrape data
# 2. Check metric names in Prometheus UI:
# http://localhost:9090
# Click "Graph" tab, then type "agent_" in metric field
```

### Docker permission error on Linux
```bash
sudo usermod -aG docker $USER
# Log out and back in
```

---

## Stop Everything

```bash
# Stop containers (keep data)
docker-compose stop

# Restart
docker-compose start

# Remove everything (careful!)
docker-compose down -v
```

---

## Next: Custom Dashboard Export

Once you've built a dashboard you like, export it:

1. Click dashboard title (top left)
2. Click **Dashboard settings** (gear icon)
3. Click **JSON Model**
4. Copy the JSON
5. Save to version control as `grafana-dashboard.json`

Others can import it by:
- **Grafana** → **Dashboards** → **New** → **Import**
- Paste JSON

---

## Production Tips

1. **Change Grafana password:**
   - Click profile → Change password
   - Use a strong password

2. **Add alert rules:**
   - Click **Alerting** → **Alert rules**
   - Create rules like: "Notify if cost > $1/day"

3. **Backup Grafana data:**
   ```bash
   docker cp hr_agent_grafana:/var/lib/grafana ./grafana_backup
   ```

4. **Use environment variables:**
   Edit `docker-compose.yml`:
   ```yaml
   environment:
     - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
   ```

---

## Quick Commands

```bash
# Start
docker-compose up -d

# Stop
docker-compose stop

# Restart
docker-compose restart

# Logs
docker-compose logs -f grafana
docker-compose logs -f prometheus

# Clean up
docker-compose down -v

# Verify metrics
curl http://localhost:8000/metrics | head -20

# Verify Prometheus
curl http://localhost:9090/-/healthy
```

---

## Resources

- **Prometheus:** http://localhost:9090
- **Grafana:** http://localhost:3000
- **Agent Metrics:** http://localhost:8000/metrics
- **Docs:** Read `GRAFANA_MONITORING_SETUP.md` for detailed guide

---

## What's Next?

✅ Grafana running
✅ Agent exposing metrics
✅ Prometheus scraping data
✅ Basic dashboards created

**Next Steps:**
1. Run agent and watch metrics update in real-time
2. Create custom panels for business metrics
3. Set up email alerts
4. Export dashboard JSON
5. Document metrics in README

Good luck! 🎯
