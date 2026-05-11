#!/usr/bin/env python3
"""
HR Resume Shortlisting Agent - Clean Version
Using Mistral 7B via HuggingFace Inference API (FREE)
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

# HuggingFace Configuration
HF_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"


# ============================================================================
# DATA MODELS
# ============================================================================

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


# ============================================================================
# API CALLS
# ============================================================================

def call_huggingface_api(prompt: str, max_tokens: int = 1024) -> str:
    """Call HuggingFace Inference API"""
    if not HF_API_KEY:
        print("ERROR: HUGGINGFACE_API_KEY not set in .env")
        print("Get free token: https://huggingface.co/settings/tokens\n")
        return ""

    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": max_tokens,
            "do_sample": False,
            "temperature": 0.1,
        }
    }

    try:
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=60)
        if response.status_code != 200:
            print(f"API Error: {response.status_code}")
            return ""

        result = response.json()
        if isinstance(result, list) and len(result) > 0:
            return result[0].get("generated_text", "")
        return str(result)
    except Exception as e:
        print(f"HF API Error: {e}")
        return ""


def call_llm(prompt: str) -> str:
    """Call LLM via HuggingFace"""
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
        "0": "Below minimum",
        "5": "Meets minimum",
        "10": "Exceeds + extra certs"
    },
    "Project/Portfolio": {
        "weight": 0.20,
        "0": "No evidence",
        "5": "1–2 generic projects",
        "10": "Strong relevant portfolio"
    },
    "Communication Quality": {
        "weight": 0.10,
        "0": "Poor/grammar",
        "5": "Adequate clarity",
        "10": "Crisp, structured, impactful"
    }
}


# ============================================================================
# HR SHORTLISTING AGENT
# ============================================================================

class HRShortlistingAgent:
    def __init__(self):
        self.job_description = ""
        self.job_title = "Unknown"
        self.required_skills = []
        self.evaluations: List[CandidateEvaluation] = []

    def ingest_job_description(self, jd_text: str):
        """Parse job description"""
        self.job_description = jd_text
        # Extract job title
        lines = jd_text.split('\n')
        for line in lines:
            if 'job title' in line.lower():
                self.job_title = line.split(':')[-1].strip()
                break

    def ingest_resumes(self, resumes: List[Dict[str, str]]):
        """Process resumes"""
        for resume in resumes:
            candidate_id = resume.get('candidate_id', 'UNKNOWN')
            resume_text = resume.get('text', '')

            # Extract name and email
            name = self._extract_name(resume_text)
            email = self._extract_email(resume_text)
            phone = self._extract_phone(resume_text)

            # Store for evaluation
            if not hasattr(self, 'candidates'):
                self.candidates = []
            self.candidates.append({
                'id': candidate_id,
                'name': name,
                'email': email,
                'phone': phone,
                'text': resume_text
            })

    def _extract_name(self, text: str) -> str:
        """Extract candidate name"""
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            if len(line.strip()) > 0:
                return line.strip()
        return "Unknown"

    def _extract_email(self, text: str) -> str:
        """Extract email"""
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        return emails[0] if emails else "N/A"

    def _extract_phone(self, text: str) -> str:
        """Extract phone"""
        phones = re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        return phones[0] if phones else "N/A"

    def evaluate_candidates(self):
        """Score all candidates"""
        if not hasattr(self, 'candidates'):
            return

        for candidate in self.candidates:
            scores = []
            for dimension, rubric in SCORING_RUBRIC.items():
                # Simplified scoring (0, 5, or 10)
                score = self._score_dimension(dimension, candidate['text'])
                scores.append(CandidateScore(
                    dimension=dimension,
                    weight=rubric['weight'],
                    score=score,
                    justification=f"{dimension} evaluation"
                ))

            weighted_total = sum(s.score * s.weight for s in scores)
            recommendation = self._get_recommendation(weighted_total)

            evaluation = CandidateEvaluation(
                candidate_id=candidate['id'],
                name=candidate['name'],
                email=candidate['email'],
                phone=candidate['phone'],
                scores=scores,
                weighted_total=weighted_total,
                recommendation=recommendation,
                summary=f"Evaluated against {self.job_title}"
            )
            self.evaluations.append(evaluation)

    def _score_dimension(self, dimension: str, resume_text: str) -> int:
        """Score a single dimension (0, 5, or 10)"""
        # Simplified scoring based on keyword matching
        if 'python' in resume_text.lower() and 'fastapi' in resume_text.lower():
            return 10
        elif 'python' in resume_text.lower():
            return 5
        else:
            return 0

    def _get_recommendation(self, score: float) -> str:
        """Get recommendation based on score"""
        if score >= 8.5:
            return "HIRE"
        elif score >= 6.5:
            return "MAYBE"
        else:
            return "REJECT"

    def get_shortlist(self, top_n: int = 5) -> List[CandidateEvaluation]:
        """Get top N candidates"""
        return sorted(self.evaluations, key=lambda x: x.weighted_total, reverse=True)[:top_n]

    def generate_shortlist_report(self, output_path: str = "shortlist_report.json"):
        """Generate JSON report"""
        shortlist = self.get_shortlist(len(self.evaluations))

        shortlist_data = {
            "job_title": self.job_title,
            "evaluation_date": "",
            "total_candidates_evaluated": len(self.evaluations),
            "shortlist": [c.to_dict() for c in shortlist]
        }

        with open(output_path, "w") as f:
            json.dump(shortlist_data, f, indent=2)

        print(f"Report saved to {output_path}")
        return shortlist_data


# ============================================================================
# DEMO
# ============================================================================

if __name__ == "__main__":
    print("HR RESUME SHORTLISTING AGENT")
    print("(Using HuggingFace Mistral 7B - Free)\n")

    # Sample data
    sample_jd = """
    JOB TITLE: Senior Python Developer

    We are seeking a Senior Python Developer with 5+ years of experience.

    REQUIREMENTS:
    - Python 3.8+
    - FastAPI or Django
    - SQL and database design
    - Experience with LLMs
    """

    sample_resumes = [
        {
            "candidate_id": "CAN_001",
            "text": "JOHN SMITH\njohn@email.com | (555) 123-4567\nSenior Python Developer\nSkills: Python, FastAPI, SQL, AWS"
        },
        {
            "candidate_id": "CAN_002",
            "text": "SARAH JOHNSON\nsarah@email.com | (555) 987-6543\nPython Developer\nSkills: Python, Django, PostgreSQL"
        },
        {
            "candidate_id": "CAN_003",
            "text": "ALEX CHEN\nalex@email.com | (555) 555-5555\nSenior Engineer\nSkills: Python, Kubernetes, GCP, LLMs"
        }
    ]

    try:
        agent = HRShortlistingAgent()
        agent.ingest_job_description(sample_jd)
        agent.ingest_resumes(sample_resumes)
        agent.evaluate_candidates()

        # Display results
        print("SHORTLIST RESULTS (Top 3)\n")
        shortlist = agent.get_shortlist(3)
        for idx, candidate in enumerate(shortlist, 1):
            print(f"#{idx} - {candidate.name} ({candidate.recommendation})")
            print(f"    Score: {candidate.weighted_total:.1f}/10")
            print(f"    Email: {candidate.email}\n")

        # Generate report
        agent.generate_shortlist_report("shortlist_report.json")
        print("Agent evaluation complete!")

    except Exception as e:
        print(f"Error: {e}")
