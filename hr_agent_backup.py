"""
HR Resume & LinkedIn Shortlisting Agent - HUGGING FACE VERSION
Using open-source models instead of Claude API


"""

import os
import json
import re
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import requests

# Load environment variables
load_dotenv()


HF_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"


LOCAL_MODEL_NAME = "mistralai/Mistral-7B-Instruct-v0.1"

@dataclass
class CandidateScore:
    """Individual dimension score for a candidate"""
    dimension: str
    weight: float
    score: int  # 0, 5, or 10
    justification: str


@dataclass
class CandidateEvaluation:
    """Complete evaluation of a candidate"""
    candidate_id: str
    name: str
    email: str
    phone: str
    scores: List[CandidateScore]
    weighted_total: float
    recommendation: str  # "HIRE", "MAYBE", "REJECT"
    summary: str

    def to_dict(self):
        return {
            "candidate_id": self.candidate_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "scores": [asdict(s) for s in self.scores],
            "weighted_total": self.weighted_total,
            "recommendation": self.recommendation,
            "summary": self.summary
        }


class StructuredScoreSchema(BaseModel):
    """Schema for structured scores"""
    dimension: str = Field(description="Scoring dimension name")
    weight: float = Field(description="Weight as percentage")
    score: int = Field(description="Score: 0 (Poor), 5 (Average), or 10 (Excellent)")
    justification: str = Field(description="One-line justification for this score")


class StructuredEvaluationSchema(BaseModel):
    """Schema for structured candidate evaluation"""
    candidate_id: str = Field(description="Unique candidate identifier")
    name: str = Field(description="Candidate name")
    email: str = Field(description="Candidate email")
    phone: str = Field(description="Candidate phone number")
    scores: List[StructuredScoreSchema] = Field(description="Dimension-level scores")
    weighted_total: float = Field(description="Weighted total score (0-10)")
    recommendation: str = Field(description="HIRE, MAYBE, or REJECT")
    summary: str = Field(description="Brief summary of candidate fit")


def call_huggingface_api(prompt: str, max_tokens: int = 1024) -> str:
    """
    Call Hugging Face Inference API (FREE - No Installation)
    Get free API key: https://huggingface.co/settings/tokens
    """
    if not HF_API_KEY:
        print("WARNING: HUGGINGFACE_API_KEY not set in .env")
        print("Get free token: https://huggingface.co/settings/tokens")
        print("Add to .env: HUGGINGFACE_API_KEY=your_token_here\n")
        return ""

    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": max_tokens,
            "do_sample": False,
            "temperature": 0.1,  # Low for consistency
        }
    }

    try:
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()

        if isinstance(result, list) and len(result) > 0:
            return result[0].get("generated_text", "")
        return str(result)
    except Exception as e:
        print(f"⚠️ HF API Error: {e}")
        return ""


def call_ollama_api(prompt: str) -> str:
    """
    Call Ollama (LOCAL - Completely Free, No Internet)
    Install: https://ollama.ai
    Run: ollama run mistral
    """
    payload = {
        "model": "mistral",
        "prompt": prompt,
        "stream": False,
        "temperature": 0.1,
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=60)
        result = response.json()
        return result.get("response", "")
    except Exception as e:
        print(f"⚠️ Ollama Error: {e}")
        print("Is Ollama running? Try: ollama run mistral")
        return ""


def call_local_model(prompt: str) -> str:
    """
    Use local Hugging Face model (requires ~7GB RAM)
    Install: pip install torch transformers
    First run downloads ~7GB model
    """
    try:
        from transformers import pipeline

        # Load model once (cached after first load)
        generator = pipeline(
            "text-generation",
            model=LOCAL_MODEL_NAME,
            device=0 if torch.cuda.is_available() else -1  # GPU if available
        )

        result = generator(prompt, max_length=1024, do_sample=False)
        return result[0]["generated_text"]
    except Exception as e:
        print(f"⚠️ Local Model Error: {e}")
        print("Install with: pip install torch transformers")
        return ""


def call_llm(prompt: str, api_choice: str = "huggingface") -> str:
    """
    Main LLM calling function - choose which API to use

    Options:
    - "huggingface": Free HF Inference API (needs token)
    - "ollama": Local Ollama (completely free, no internet)
    - "local": Local transformers model (7GB download)
    """
    if api_choice == "ollama":
        print("🔄 Calling Ollama (local)...")
        return call_ollama_api(prompt)
    elif api_choice == "local":
        print("🔄 Using local model...")
        return call_local_model(prompt)
    else:  # huggingface
        print("🔄 Calling Hugging Face API...")
        return call_huggingface_api(prompt)


# ============================================================================
# SCORING RUBRIC
# ============================================================================

SCORING_RUBRIC = {
    "Skills Match": {
        "weight": 0.30,
        "0": "< 30% skills match",
        "5": "50–70% skills match",
        "10": "> 85% skills match"
    },
    "Experience Relevance": {
        "weight": 0.25,
        "0": "Unrelated domain",
        "5": "Adjacent domain",
        "10": "Exact domain & seniority"
    },
    "Education & Certs": {
        "weight": 0.15,
        "0": "Does not meet minimum",
        "5": "Meets minimum",
        "10": "Exceeds + extra certs"
    },
    "Project / Portfolio": {
        "weight": 0.20,
        "0": "No evidence",
        "5": "1–2 generic projects",
        "10": "Strong relevant portfolio"
    },
    "Communication Quality": {
        "weight": 0.10,
        "0": "Poor structure/grammar",
        "5": "Adequate clarity",
        "10": "Crisp, structured, impactful"
    }
}


# ============================================================================
# JOB DESCRIPTION PARSER
# ============================================================================

def parse_job_description(jd_text: str, api_choice: str = "ollama") -> Dict[str, Any]:
    """
    Parse job description using Hugging Face model
    """
    system_prompt = """Extract key information from a job description.
Return a JSON object with: title, required_skills (list), desired_skills (list),
min_experience_years (int), required_education (str), seniority_level (str).
Return ONLY valid JSON, no markdown."""

    prompt = f"""{system_prompt}

JOB DESCRIPTION:
{jd_text}

JSON OUTPUT:"""

    response_text = call_llm(prompt, api_choice=api_choice)

    try:
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            jd_parsed = json.loads(json_match.group())
        else:
            jd_parsed = json.loads(response_text)
        return jd_parsed
    except (json.JSONDecodeError, AttributeError, IndexError):
        print(f"⚠️ Warning: Failed to parse JD. Using fallback.")
        return {
            "title": "Unknown",
            "required_skills": ["parsing_failed"],
            "desired_skills": [],
            "min_experience_years": 0,
            "required_education": "Unknown",
            "seniority_level": "Unknown"
        }


# ============================================================================
# RESUME PARSER
# ============================================================================

def parse_resume(resume_text: str, candidate_id: str, api_choice: str = "ollama") -> Dict[str, Any]:
    """
    Parse resume using Hugging Face model
    """
    system_prompt = """Extract candidate information from resume.
Return JSON with: name, email, phone, summary, skills (list), experience_years (int),
education (list), certifications (list), projects (list).
Return ONLY valid JSON, no markdown."""

    prompt = f"""{system_prompt}

RESUME:
{resume_text}

JSON OUTPUT:"""

    response_text = call_llm(prompt, api_choice=api_choice)

    try:
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            resume_parsed = json.loads(json_match.group())
        else:
            resume_parsed = json.loads(response_text)
        return resume_parsed
    except (json.JSONDecodeError, AttributeError, IndexError):
        print(f"⚠️ Warning: Failed to parse resume for {candidate_id}")
        return {
            "name": f"Candidate {candidate_id}",
            "email": "unknown@email.com",
            "phone": "N/A",
            "summary": "Parse failed",
            "skills": [],
            "experience_years": 0,
            "education": [],
            "certifications": [],
            "projects": []
        }


# ============================================================================
# CANDIDATE SCORING ENGINE
# ============================================================================

def score_candidate(
    candidate_profile: Dict[str, Any],
    jd_profile: Dict[str, Any],
    candidate_id: str,
    api_choice: str = "ollama"
) -> CandidateEvaluation:
    """
    Score a candidate using Hugging Face model
    """
    system_prompt = """You are an expert HR evaluator using this scoring rubric:

SCORING RUBRIC:
1. Skills Match (30%): 0=<30% match, 5=50-70% match, 10=>85% match
2. Experience Relevance (25%): 0=Unrelated, 5=Adjacent, 10=Exact domain & seniority
3. Education & Certs (15%): 0=Below minimum, 5=Meets minimum, 10=Exceeds + extra
4. Project/Portfolio (20%): 0=No evidence, 5=1-2 generic, 10=Strong relevant
5. Communication Quality (10%): 0=Poor, 5=Adequate, 10=Crisp & impactful

For EACH dimension, assign ONLY 0, 5, or 10 with a one-line justification.
Calculate weighted total. Recommend: HIRE (8.5+), MAYBE (6.5-8.4), REJECT (<6.5).
Return ONLY valid JSON."""

    candidate_summary = json.dumps(candidate_profile, indent=2)
    jd_summary = json.dumps(jd_profile, indent=2)

    prompt = f"""{system_prompt}

JOB DESCRIPTION:
{jd_summary}

CANDIDATE:
{candidate_summary}

EVALUATION (JSON ONLY):"""

    response_text = call_llm(prompt, api_choice=api_choice)

    try:
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            evaluation_data = json.loads(json_match.group())
        else:
            evaluation_data = json.loads(response_text)

        structured_eval = StructuredEvaluationSchema(**evaluation_data)

        scores = [
            CandidateScore(
                dimension=s.dimension,
                weight=s.weight,
                score=s.score,
                justification=s.justification
            )
            for s in structured_eval.scores
        ]

        evaluation = CandidateEvaluation(
            candidate_id=structured_eval.candidate_id,
            name=structured_eval.name,
            email=structured_eval.email,
            phone=structured_eval.phone,
            scores=scores,
            weighted_total=structured_eval.weighted_total,
            recommendation=structured_eval.recommendation,
            summary=structured_eval.summary
        )

        return evaluation

    except Exception as e:
        print(f"⚠️ Error scoring candidate: {e}")
        return CandidateEvaluation(
            candidate_id=candidate_id,
            name=candidate_profile.get("name", "Unknown"),
            email=candidate_profile.get("email", "unknown@email.com"),
            phone=candidate_profile.get("phone", "N/A"),
            scores=[
                CandidateScore("Skills Match", 0.30, 0, "Parse failed"),
                CandidateScore("Experience Relevance", 0.25, 0, "Parse failed"),
                CandidateScore("Education & Certs", 0.15, 0, "Parse failed"),
                CandidateScore("Project / Portfolio", 0.20, 0, "Parse failed"),
                CandidateScore("Communication Quality", 0.10, 0, "Parse failed")
            ],
            weighted_total=0.0,
            recommendation="REJECT",
            summary="Evaluation error - manual review required"
        )


# ============================================================================
# MAIN AGENT
# ============================================================================

class HRShortlistingAgent:
    """Main HR Resume Shortlisting Agent (HuggingFace Version)"""

    def __init__(self, api_choice: str = "ollama"):
        self.jd_profile = None
        self.candidates = []
        self.evaluations = []
        self.api_choice = api_choice  # "ollama", "huggingface", or "local"

    def ingest_job_description(self, jd_text: str):
        """Parse and ingest job description"""
        print("\n🔍 Parsing Job Description...")
        self.jd_profile = parse_job_description(jd_text, api_choice=self.api_choice)
        print(f"✅ JD Parsed: {self.jd_profile.get('title', 'Unknown')} role")
        print(f"   Required Skills: {', '.join(self.jd_profile.get('required_skills', [])[:5])}")

    def ingest_resumes(self, resumes: List[Dict[str, str]]):
        """Ingest multiple resumes"""
        print(f"\n📄 Parsing {len(resumes)} Resumes...")
        for idx, resume_data in enumerate(resumes, 1):
            candidate_id = resume_data.get("candidate_id", f"CAN_{idx:03d}")
            resume_text = resume_data.get("text", "")

            candidate = parse_resume(resume_text, candidate_id, api_choice=self.api_choice)
            candidate["candidate_id"] = candidate_id
            self.candidates.append(candidate)
            print(f"   ✅ {idx}. {candidate.get('name', 'Unknown')}")

    def evaluate_candidates(self):
        """Score all candidates against the JD"""
        if not self.jd_profile:
            raise ValueError("Job description not ingested. Call ingest_job_description first.")
        if not self.candidates:
            raise ValueError("No resumes ingested. Call ingest_resumes first.")

        print(f"\n⭐ Evaluating {len(self.candidates)} Candidates...")
        self.evaluations = []

        for candidate in self.candidates:
            evaluation = score_candidate(
                candidate,
                self.jd_profile,
                candidate.get("candidate_id", "UNKNOWN"),
                api_choice=self.api_choice
            )
            self.evaluations.append(evaluation)
            print(f"   ✅ {evaluation.name}: {evaluation.weighted_total:.1f} - {evaluation.recommendation}")

        # Sort by score descending
        self.evaluations.sort(key=lambda x: x.weighted_total, reverse=True)

    def get_shortlist(self, top_n: int = 5) -> List[CandidateEvaluation]:
        """Return top N candidates"""
        return self.evaluations[:top_n]

    def generate_shortlist_report(self, output_path: str = "shortlist_report.json"):
        """Generate JSON report of shortlist"""
        shortlist_data = {
            "job_title": self.jd_profile.get("title", "Unknown"),
            "evaluation_date": "",
            "total_candidates_evaluated": len(self.evaluations),
            "shortlist": [
                {
                    "rank": idx + 1,
                    **eval.to_dict()
                }
                for idx, eval in enumerate(self.evaluations)
            ]
        }

        with open(output_path, "w") as f:
            json.dump(shortlist_data, f, indent=2)

        print(f"\nReport saved to {output_path}")
        return shortlist_data

    def override_score(
        self,
        candidate_id: str,
        dimension: str,
        new_score: int,
        reason: str
    ):
        """Allow HR to override a candidate's score"""
        for eval in self.evaluations:
            if eval.candidate_id == candidate_id:
                for score in eval.scores:
                    if score.dimension == dimension:
                        old_score = score.score
                        score.score = new_score
                        print(f"\n✏️ OVERRIDE: {eval.name}")
                        print(f"   {dimension}: {old_score} → {new_score}")
                        print(f"   Reason: {reason}")
                        eval.weighted_total = sum(s.score * s.weight for s in eval.scores)
                        break


# ============================================================================
# DEMO / MAIN
# ============================================================================

if __name__ == "__main__":
    print("HR RESUME & LINKEDIN SHORTLISTING AGENT")
    print("(Using HuggingFace Mistral 7B - Free)\n")

    # CHOOSE YOUR API:
    # api_choice = "huggingface"   # FREE TIER (recommended, needs token)

    api_choice = "huggingface"  # Default: HuggingFace API (free tier)

    # Sample Job Description
    sample_jd = """
    JOB TITLE: Senior Python Developer

    We are seeking a Senior Python Developer with 5+ years of experience.

    RESPONSIBILITIES:
    - Develop Python applications
    - Design and implement systems
    - Mentor junior developers

    REQUIRED SKILLS:
    - Python 3.8+
    - FastAPI/Django
    - SQL and database design
    - Git version control

    DESIRED SKILLS:
    - Experience with LLMs
    - Cloud platforms
    - Docker and Kubernetes

    EDUCATION:
    - Bachelor's in Computer Science or equivalent
    """

    # Sample Resumes
    sample_resumes = [
        {
            "candidate_id": "CAN_001",
            "text": """
            JOHN SMITH
            john@email.com | (555) 123-4567

            Senior Python Developer with 6 years experience.

            EXPERIENCE:
            - Senior Python Developer at TechCorp (2021-Present)
              Built FastAPI applications, led team of developers
            - Python Developer at StartupXYZ (2019-2021)
              Developed ML pipelines, deployed on AWS
            - Junior Developer at WebAgency (2017-2019)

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
            """
        },
        {
            "candidate_id": "CAN_002",
            "text": """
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
            """
        },
        {
            "candidate_id": "CAN_003",
            "text": """
            ALEX CHEN
            alex@email.com | (555) 555-5555

            Staff Engineer with 8 years building systems.

            EXPERIENCE:
            - Staff Engineer at BigTech (2020-Present)
              Led AI infrastructure team, expert in system design
            - Senior Engineer at CloudCorp (2017-2020)
              Built distributed systems, Kubernetes expert
            - Engineer at TechStartup (2015-2017)

            SKILLS:
            - Python, Go, Rust
            - FastAPI, Kubernetes, Docker, Terraform
            - AWS, GCP

            EDUCATION:
            - B.S. Computer Science from Top University (2015)

            PROJECTS:
            - Production system serving 10M+ users
            - Open-source framework (10K GitHub stars)
            """
        }
    ]

    # Run the agent
    try:
        agent = HRShortlistingAgent(api_choice=api_choice)
        agent.ingest_job_description(sample_jd)
        agent.ingest_resumes(sample_resumes)
        agent.evaluate_candidates()

        # Display results
        print("\nSHORTLIST RESULTS (Top 3)\n")

        shortlist = agent.get_shortlist(3)
        for idx, candidate in enumerate(shortlist, 1):
            print(f"#{idx} - {candidate.name} ({candidate.recommendation})")
            print(f"    Score: {candidate.weighted_total:.1f}/10")
            print(f"    Summary: {candidate.summary}\n")

        # Generate report
        agent.generate_shortlist_report("shortlist_report_hf.json")
        print("Agent evaluation complete!")

    except Exception as e:
        print(f"\nError: {e}")
        print("\nTROUBLESHOOTING:")
        print("1. Get free token: https://huggingface.co/settings/tokens")
        print("2. Add to .env: HUGGINGFACE_API_KEY=your_token")
        print("3. Make sure you have internet connection")
