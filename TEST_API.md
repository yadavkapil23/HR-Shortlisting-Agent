# Testing the API - Quick Guide

Once both the backend and frontend are running, you can test the API endpoints.

---

## 🧪 Test with Postman or cURL

### 1. Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "ok",
  "message": "HR Resume Shortlisting Agent API",
  "version": "1.0.0",
  "timestamp": "2024-05-11T10:30:00.123456"
}
```

---

### 2. Create a Job

```bash
curl -X POST http://localhost:8000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "job_title": "Senior Python Developer",
    "job_description": "We are seeking a Senior Python Developer with 5+ years experience. Required: Python, FastAPI, SQL. Nice to have: Kubernetes, LLMs.",
    "department": "Engineering",
    "required_skills": ["Python", "FastAPI", "SQL"],
    "desired_skills": ["Kubernetes", "LLMs"],
    "min_experience_years": 5
  }'
```

Response:
```json
{
  "id": "JOB_abc123_1234567890",
  "job_title": "Senior Python Developer",
  "job_description": "...",
  "department": "Engineering",
  "required_skills": ["Python", "FastAPI", "SQL"],
  "created_at": "2024-05-11T10:30:00.123456",
  "status": "active"
}
```

Save the `id` for the next step.

---

### 3. Create Sample Resumes

Create `resume1.txt`:
```
JOHN SMITH
john@email.com | (555) 123-4567

Senior Python Developer with 6 years experience.

EXPERIENCE:
- Senior Python Developer at TechCorp (2021-Present)
  Built FastAPI applications, led team of developers
- Python Developer at StartupXYZ (2019-2021)
  Developed ML pipelines, deployed on AWS

SKILLS:
- Python, JavaScript, SQL
- FastAPI, Django, Docker
- PostgreSQL, AWS

EDUCATION:
- B.S. Computer Science (2017)
- AWS Certified Solutions Architect (2022)

PROJECTS:
- Built AI customer support system
- Led data pipeline project (1M records/day)
```

Create `resume2.txt`:
```
SARAH JOHNSON
sarah@email.com | (555) 987-6543

Full-stack developer with 3 years Python experience.

EXPERIENCE:
- Python Developer at WebCorp (2022-Present)
  Built REST APIs with Django
- Frontend Developer at Startup (2021-2022)

SKILLS:
- Python, JavaScript, HTML/CSS
- Django, React, PostgreSQL

EDUCATION:
- B.S. Web Development (2021)

PROJECTS:
- Built simple chatbot
- Personal portfolio website
```

---

### 4. Start Evaluation

```bash
curl -X POST http://localhost:8000/api/evaluations \
  -F "job_id=JOB_abc123_1234567890" \
  -F "job_title=Senior Python Developer" \
  -F "job_description=We are seeking a Senior Python Developer with 5+ years experience. Required: Python, FastAPI, SQL." \
  -F "resumes=@resume1.txt" \
  -F "resumes=@resume2.txt"
```

Response:
```json
{
  "id": "EVAL_xyz789_1234567890",
  "job_id": "JOB_abc123_1234567890",
  "job_title": "Senior Python Developer",
  "total_candidates": 2,
  "created_at": "2024-05-11T10:35:00.123456",
  "status": "completed",
  "shortlist": [
    {
      "rank": 1,
      "candidate_id": "CAN_001",
      "name": "JOHN SMITH",
      "email": "john@email.com",
      "weighted_total": 9.2,
      "recommendation": "HIRE",
      "scores": [...]
    },
    {
      "rank": 2,
      "candidate_id": "CAN_002",
      "name": "SARAH JOHNSON",
      "email": "sarah@email.com",
      "weighted_total": 7.4,
      "recommendation": "MAYBE",
      "scores": [...]
    }
  ]
}
```

Save the `id` (EVAL_xyz789...) for the next steps.

---

### 5. Get Evaluation Details

```bash
curl http://localhost:8000/api/evaluations/EVAL_xyz789_1234567890
```

Returns the full evaluation with all candidate details.

---

### 6. Override a Score

```bash
curl -X POST http://localhost:8000/api/evaluations/EVAL_xyz789_1234567890/override \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": "CAN_001",
    "dimension": "Experience Relevance",
    "new_score": 10,
    "reason": "Candidate demonstrated exceptional experience in technical interview"
  }'
```

Response:
```json
{
  "message": "Override recorded",
  "override": {
    "dimension": "Experience Relevance",
    "old_score": 9,
    "new_score": 10,
    "reason": "Candidate demonstrated exceptional experience in technical interview",
    "timestamp": "2024-05-11T10:40:00.123456"
  }
}
```

---

### 7. Export Results

```bash
curl http://localhost:8000/api/evaluations/EVAL_xyz789_1234567890/export > results.json
```

Saves the full evaluation to `results.json`.

---

## 🌐 Test in Browser

Open **http://localhost:3000**

1. Click "New Evaluation"
2. Fill in job details (copy from above)
3. Click "Next"
4. Upload resume1.txt and resume2.txt
5. Click "Evaluate"
6. View results
7. Try "Override Score"

---

## 📊 Verify Results

Check the files created:
```bash
# View generated report
cat results/EVAL_*.json

# View saved evaluation
ls -la results/
```

---

## ✅ Success Checklist

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:3000
- [ ] Health check returns "ok"
- [ ] Can create a job
- [ ] Can start evaluation with resumes
- [ ] Can view evaluation results
- [ ] Can override scores
- [ ] Can export results
- [ ] Results file created in `results/` folder

---

## 🐛 Troubleshooting

**Backend won't start:**
```bash
# Check if port 8000 is already in use
netstat -ano | findstr :8000
# Kill the process or use different port
python api.py --port 8001
```

**API returns 500 error:**
- Check Python error messages in Terminal 1
- Verify HuggingFace API key is set in .env
- Check internet connection

**Resume file upload fails:**
- Make sure files are .txt format (for testing)
- Keep file size under 50MB
- Use ASCII characters in filename

**Evaluation is slow:**
- First evaluation downloads the model (~4GB)
- Subsequent evaluations are faster
- Free HuggingFace tier has rate limits

---

## 📝 Sample Commands (PowerShell)

If using PowerShell instead of bash:

```powershell
# Create job
$body = @{
    job_title = "Senior Python Developer"
    job_description = "5+ years experience. Required: Python, FastAPI, SQL"
    required_skills = @("Python", "FastAPI", "SQL")
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/api/jobs" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

---

**Ready to test! Good luck with your internship evaluation!** 🚀
