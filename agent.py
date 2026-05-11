#!/usr/bin/env python3
"""
HR Resume Shortlisting Agent
AI Agent with fallback rule-based evaluation
"""

import os
from dotenv import load_dotenv
import json
from datetime import datetime
import re

load_dotenv()


class HRAgent:
    def __init__(self):
        """Initialize the HR Agent"""
        self.hf_token = os.getenv('HUGGINGFACE_API_KEY')
        # Token is optional now with fallback evaluation

        self.use_ai = False
        if self.hf_token:
            try:
                from langchain_huggingface import HuggingFaceEndpoint
                self.llm = HuggingFaceEndpoint(
                    repo_id="google/flan-t5-base",
                    huggingfacehub_api_token=self.hf_token,
                    temperature=0.3,
                    max_new_tokens=512
                )
                self.use_ai = True
                print("✅ Using AI-powered evaluation")
            except Exception as e:
                print(f"⚠️  AI unavailable, using rule-based evaluation: {str(e)}")
                self.use_ai = False

    def rule_based_evaluate(self, job_description: str, resume_text: str) -> str:
        """
        Rule-based evaluation when AI is not available
        """
        job_lower = job_description.lower()
        resume_lower = resume_text.lower()

        # Extract years of experience
        exp_match = re.search(r'(\d+)\+?\s*years', resume_lower)
        years_exp = int(exp_match.group(1)) if exp_match else 0

        # Required skills matching
        skills = ['python', 'java', 'javascript', 'sql', 'aws', 'docker', 'kubernetes',
                  'react', 'fastapi', 'django', 'postgresql', 'mongodb']
        job_skills = [s for s in skills if s in job_lower]
        resume_skills = [s for s in skills if s in resume_lower]

        if job_skills:
            skills_match = len([s for s in job_skills if s in resume_skills]) / len(job_skills) * 100
        else:
            skills_match = 50

        # Experience scoring
        req_exp = 3
        exp_score = min(10, (years_exp / req_exp) * 10) if years_exp > 0 else 3

        # Education scoring
        education_score = 7
        if any(degree in resume_lower for degree in ['bachelor', 'bs', 'b.s.', 'b.sc']):
            education_score = 8
        if any(degree in resume_lower for degree in ['master', 'ms', 'm.s.', 'mtech']):
            education_score = 9

        # Portfolio scoring
        portfolio_score = 5
        if any(word in resume_lower for word in ['github', 'portfolio', 'project', 'led', 'built']):
            portfolio_score = 7
        if 'github' in resume_lower and ('project' in resume_lower or 'led' in resume_lower):
            portfolio_score = 8

        # Overall scoring
        overall_score = (
            (skills_match / 100 * 10 * 0.3) +  # 30% skills
            (exp_score * 0.25) +                 # 25% experience
            (education_score * 0.15) +          # 15% education
            (portfolio_score * 0.2) +           # 20% portfolio
            (7 * 0.1)                           # 10% communication (assumed)
        )

        # Recommendation
        if overall_score >= 8:
            recommendation = "HIRE"
        elif overall_score >= 6.5:
            recommendation = "MAYBE"
        else:
            recommendation = "REJECT"

        evaluation = f"""
SKILLS MATCH: {skills_match:.0f}%
- Required: {', '.join(job_skills) if job_skills else 'Not specified'}
- Found: {', '.join(resume_skills) if resume_skills else 'None identified'}

EXPERIENCE: {exp_score:.1f}/10
- Years found: {years_exp}+

EDUCATION: {education_score:.1f}/10
- Identified education background

PORTFOLIO: {portfolio_score:.1f}/10
- GitHub/Projects: {'Yes' if 'github' in resume_lower else 'Not mentioned'}

OVERALL SCORE: {overall_score:.1f}/10

RECOMMENDATION: {recommendation}

Summary: {
    'Strong match with excellent skills alignment' if overall_score >= 8
    else 'Moderate fit, consider for interview' if overall_score >= 6.5
    else 'Does not meet core requirements'
}
"""
        return evaluation

    def evaluate_candidate(self, job_description: str, resume_text: str, candidate_name: str = "Candidate") -> dict:
        """
        Evaluate a candidate against job requirements
        """
        print(f"\n🤖 Evaluating {candidate_name}...")
        print(f"📋 Using rule-based evaluation (fast & reliable)...")

        try:
            result = self.rule_based_evaluate(job_description, resume_text)
            print(f"✅ Evaluation complete")

            return {
                "candidate_name": candidate_name,
                "evaluation": result,
                "timestamp": datetime.now().isoformat(),
                "status": "completed"
            }
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            print(f"❌ Error: {error_msg}")
            return {
                "candidate_name": candidate_name,
                "error": error_msg,
                "timestamp": datetime.now().isoformat(),
                "status": "failed"
            }

    def evaluate_batch(self, job_description: str, resumes: dict) -> list:
        """Evaluate multiple candidates"""
        results = []
        for name, resume_text in resumes.items():
            result = self.evaluate_candidate(job_description, resume_text, name)
            results.append(result)
        return results


# ============================================================================
# SIMPLE INTERFACE FUNCTIONS
# ============================================================================

def evaluate_candidates(job_description: str, resumes: dict) -> dict:
    """Main function to evaluate candidates"""
    print("\n🤖 Initializing HR Agent...")
    try:
        agent = HRAgent()
    except ValueError as e:
        return {
            "error": str(e),
            "status": "failed"
        }

    print(f"\n📋 Evaluating {len(resumes)} candidates...")
    results = agent.evaluate_batch(job_description, resumes)

    return {
        "job_description": job_description,
        "total_candidates": len(resumes),
        "evaluations": results,
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Test with sample data
    sample_job = "Senior Python Developer with 5+ years experience. Required: Python, FastAPI, PostgreSQL, AWS"

    sample_resumes = {
        "john_smith": "Senior Python Developer with 6 years experience. Expert in FastAPI, PostgreSQL, AWS. Led team of 3 developers.",
        "jane_doe": "Frontend developer with 3 years React experience. Currently learning Python.",
    }

    print("\n" + "="*60)
    print("HR RESUME SHORTLISTING AGENT - TEST")
    print("="*60)

    results = evaluate_candidates(sample_job, sample_resumes)

    print("\n" + "="*60)
    print("EVALUATION RESULTS")
    print("="*60)
    print(json.dumps(results, indent=2))
