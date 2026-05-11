#!/usr/bin/env python3
"""
HR Resume Shortlisting Agent
AI Agent with reasoning, planning, and decision-making capabilities
"""

from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain_community.llms import HuggingFaceHub
from langchain.memory import ConversationBufferMemory
from langchain import hub
import os
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

# ============================================================================
# AGENT TOOLS
# ============================================================================

def parse_resume(resume_text: str) -> str:
    """Extract key information from resume"""
    return f"Resume parsed: {resume_text[:200]}..."


def analyze_skills_match(job_description: str, resume_text: str) -> str:
    """Analyze how well resume skills match job requirements"""
    # Simple keyword matching for now
    job_keywords = set(job_description.lower().split())
    resume_keywords = set(resume_text.lower().split())
    match = len(job_keywords & resume_keywords) / len(job_keywords) * 100
    return f"Skills match score: {match:.1f}%"


def evaluate_experience(job_description: str, resume_text: str) -> str:
    """Evaluate candidate experience against job requirements"""
    if "years" in resume_text.lower():
        return "Candidate has relevant experience mentioned in resume"
    return "Experience level unclear from resume"


def make_hiring_decision(evaluation_notes: str) -> str:
    """Make final hiring recommendation based on evaluation"""
    if "strong" in evaluation_notes.lower() or "excellent" in evaluation_notes.lower():
        return "HIRE - Strong candidate"
    elif "good" in evaluation_notes.lower() or "adequate" in evaluation_notes.lower():
        return "MAYBE - Consider for interview"
    else:
        return "REJECT - Does not meet requirements"


# ============================================================================
# HR AGENT
# ============================================================================

class HRAgent:
    def __init__(self):
        """Initialize the HR Agent"""
        self.hf_token = os.getenv('HUGGINGFACE_API_KEY')
        if not self.hf_token:
            raise ValueError("HUGGINGFACE_API_KEY not set in .env")

        # Initialize LLM
        self.llm = HuggingFaceHub(
            repo_id="mistralai/Mistral-7B-Instruct-v0.1",
            huggingfacehub_api_token=self.hf_token,
            model_kwargs={"temperature": 0.3, "max_length": 512}
        )

        # Define agent tools
        self.tools = [
            Tool(
                name="ParseResume",
                func=parse_resume,
                description="Extract key information from a resume text"
            ),
            Tool(
                name="AnalyzeSkillsMatch",
                func=analyze_skills_match,
                description="Analyze how well candidate skills match job requirements"
            ),
            Tool(
                name="EvaluateExperience",
                func=evaluate_experience,
                description="Evaluate candidate's experience level"
            ),
            Tool(
                name="MakeDecision",
                func=make_hiring_decision,
                description="Make final hiring recommendation based on evaluation"
            ),
        ]

        # Initialize agent with ReAct prompt
        prompt = hub.pull("hwchase17/react")

        # Create agent
        agent = create_react_agent(self.llm, self.tools, prompt)

        # Create agent executor
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True
        )

    def evaluate_candidate(self, job_description: str, resume_text: str, candidate_name: str = "Candidate") -> dict:
        """
        Evaluate a candidate against job requirements

        Args:
            job_description: Job posting details
            resume_text: Candidate resume content
            candidate_name: Name of candidate

        Returns:
            dict with evaluation results
        """
        prompt = f"""
You are an expert HR agent evaluating a candidate.

Job Description:
{job_description}

Candidate: {candidate_name}
Resume:
{resume_text}

Please evaluate this candidate by:
1. Analyzing their skills match with the job
2. Evaluating their experience level
3. Assessing overall fit
4. Making a hiring recommendation

Be thorough but concise. Consider all factors before making your decision.
"""

        try:
            result = self.agent_executor.invoke({"input": prompt})
            output = result.get("output", "No evaluation generated")

            return {
                "candidate_name": candidate_name,
                "evaluation": output,
                "timestamp": datetime.now().isoformat(),
                "status": "completed"
            }
        except Exception as e:
            return {
                "candidate_name": candidate_name,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "status": "failed"
            }

    def evaluate_batch(self, job_description: str, resumes: dict) -> list:
        """
        Evaluate multiple candidates

        Args:
            job_description: Job posting
            resumes: dict of {candidate_name: resume_text}

        Returns:
            list of evaluation results
        """
        results = []
        for name, resume_text in resumes.items():
            result = self.evaluate_candidate(job_description, resume_text, name)
            results.append(result)

        return results


# ============================================================================
# SIMPLE INTERFACE FUNCTIONS
# ============================================================================

def evaluate_candidates(job_description: str, resumes: dict) -> dict:
    """
    Main function to evaluate candidates

    Args:
        job_description: Job posting details
        resumes: dict of {filename: resume_text}

    Returns:
        dict with all evaluations
    """
    print("\nInitializing HR Agent...")
    agent = HRAgent()

    print(f"\nEvaluating {len(resumes)} candidates for: {job_description[:100]}...")
    results = agent.evaluate_batch(job_description, resumes)

    return {
        "job_description": job_description,
        "total_candidates": len(resumes),
        "evaluations": results,
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Test with sample data
    sample_job = "Senior Python Developer with 5+ years experience. Required: Python, FastAPI, PostgreSQL"

    sample_resumes = {
        "john_smith.txt": "Python Developer with 6 years experience. Expert in FastAPI, PostgreSQL, AWS. Led team of 3.",
        "jane_doe.txt": "Frontend developer with 3 years React experience. Learning Python.",
    }

    results = evaluate_candidates(sample_job, sample_resumes)
    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    print(json.dumps(results, indent=2))
