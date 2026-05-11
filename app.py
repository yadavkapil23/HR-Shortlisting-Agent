#!/usr/bin/env python3
"""
HR Resume Shortlisting Agent - Gradio Interface
Run the agent with a simple web interface for HuggingFace Spaces
"""

import gradio as gr
from agent import HRAgent
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize agent
try:
    agent = HRAgent()
    agent_ready = True
except Exception as e:
    agent_ready = False
    error_msg = str(e)


def evaluate_candidates(job_description: str, resume_text: str) -> str:
    """
    Evaluate candidates using the HR Agent

    Args:
        job_description: Job posting details
        resume_text: Resume text (can be multiple resumes separated by ---)

    Returns:
        Evaluation results as formatted text
    """
    if not agent_ready:
        return f"❌ Error: Agent not initialized. {error_msg}"

    if not job_description.strip():
        return "❌ Please provide a job description"

    if not resume_text.strip():
        return "❌ Please provide at least one resume"

    try:
        # Split resumes if multiple are provided
        resume_sections = resume_text.split("---")
        resumes = {}

        for i, section in enumerate(resume_sections, 1):
            section = section.strip()
            if section:
                resumes[f"candidate_{i}"] = section

        if not resumes:
            return "❌ No valid resumes found"

        # Evaluate each candidate
        results = []
        for name, resume in resumes.items():
            print(f"\nEvaluating {name}...")
            result = agent.evaluate_candidate(job_description, resume, name)
            results.append(result)

        # Format results
        output = f"📋 HR AGENT EVALUATION RESULTS\n"
        output += f"{'='*50}\n"
        output += f"Job Description: {job_description[:100]}...\n"
        output += f"Candidates Evaluated: {len(results)}\n"
        output += f"{'='*50}\n\n"

        for result in results:
            output += f"👤 {result.get('candidate_name', 'Unknown')}\n"
            output += f"Status: {result.get('status', 'unknown')}\n"

            if result.get('status') == 'completed':
                output += f"Evaluation:\n{result.get('evaluation', 'No evaluation')}\n"
            else:
                output += f"Error: {result.get('error', 'Unknown error')}\n"

            output += "\n" + "-"*50 + "\n\n"

        return output

    except Exception as e:
        return f"❌ Error during evaluation: {str(e)}"


def format_instructions() -> str:
    """Get usage instructions"""
    return """
## 🤖 HR Resume Shortlisting Agent

**Instructions:**

1. **Enter Job Description** - Describe the position, required skills, experience level
2. **Enter Resumes** - Paste resume text (separate multiple resumes with `---`)
3. **Click Evaluate** - Agent will analyze and provide hiring recommendations

**Example Resume Separator:**
```
[Resume 1]
---
[Resume 2]
---
[Resume 3]
```

**Agent Capabilities:**
- ✅ Multi-step reasoning about candidates
- ✅ Skill match analysis
- ✅ Experience evaluation
- ✅ Hiring recommendations
- ✅ Explainable decisions

**Tips:**
- Provide detailed job descriptions for better evaluation
- Include key skills and experience requirements
- Agent considers education, experience, and skills match
"""


# ============================================================================
# GRADIO INTERFACE
# ============================================================================

def create_interface():
    """Create and return Gradio interface"""

    with gr.Blocks(title="HR Resume Agent", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 🤖 HR Resume Shortlisting Agent")
        gr.Markdown("AI-powered candidate evaluation with intelligent reasoning")

        with gr.Tabs():
            # Evaluation Tab
            with gr.Tab("Evaluate Candidates"):
                gr.Markdown(format_instructions())

                with gr.Row():
                    with gr.Column():
                        job_desc = gr.Textbox(
                            label="Job Description",
                            placeholder="e.g., Senior Python Developer with 5+ years experience. Required: Python, FastAPI, PostgreSQL",
                            lines=6
                        )

                    with gr.Column():
                        resume_input = gr.Textbox(
                            label="Resumes (separate multiple with ---)",
                            placeholder="Paste resume text here. Use --- to separate multiple resumes.",
                            lines=6
                        )

                eval_button = gr.Button("🔍 Evaluate Candidates", variant="primary", size="lg")

                results_output = gr.Textbox(
                    label="Evaluation Results",
                    lines=15,
                    interactive=False,
                    show_copy_button=True
                )

                eval_button.click(
                    fn=evaluate_candidates,
                    inputs=[job_desc, resume_input],
                    outputs=results_output
                )

            # About Tab
            with gr.Tab("About"):
                gr.Markdown("""
## About HR Resume Agent

**What is this?**
An AI-powered agent that evaluates resumes against job descriptions using multi-step reasoning and decision-making.

**How does it work?**
1. Agent reads job description and requirements
2. Parses and analyzes each resume
3. Evaluates skills match and experience level
4. Makes hiring recommendations with explanations

**Technology:**
- **LangChain** - Agent framework
- **Mistral 7B** - Language model
- **HuggingFace** - Model hosting
- **Gradio** - Web interface

**Agent Capabilities:**
- 🧠 Multi-step reasoning
- 🔍 Resume parsing and analysis
- 📊 Skills matching
- 💼 Experience evaluation
- 📝 Explainable decisions

**Limitations:**
- Evaluates based on provided text only
- Requires clear job descriptions for best results
- English language resumes only
- May not catch implicit skills

**Use Cases:**
- Initial resume screening
- Candidate ranking
- Hiring decision support
- Resume parsing at scale

---
*Developed as an AI agent for internship assignment*
                """)

    return demo


if __name__ == "__main__":
    print("\n" + "="*60)
    print("HR RESUME SHORTLISTING AGENT")
    print("="*60)

    if not agent_ready:
        print(f"⚠️  Warning: Agent not ready. {error_msg}")
        print("Make sure HUGGINGFACE_API_KEY is set in .env")

    interface = create_interface()

    print("\n🚀 Starting Gradio interface...")
    print("📱 Open http://localhost:7860 in your browser")
    print("\nPress Ctrl+C to stop")
    print("="*60 + "\n")

    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
