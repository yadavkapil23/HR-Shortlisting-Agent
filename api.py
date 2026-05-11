#!/usr/bin/env python3
"""
HR Resume Shortlisting Agent - REST API with PostgreSQL Database
Production-ready Flask API for frontend integration with persistent storage
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime
import json
import os
import uuid
from pathlib import Path

from hr_agent import HRShortlistingAgent
from models import init_db, get_session, Job, Evaluation, ScoreOverride

# ============================================================================
# FLASK APP SETUP
# ============================================================================

app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULTS_FOLDER'] = 'results'

# Create folders
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)

# Initialize database
init_db()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def generate_id(prefix):
    """Generate unique ID"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"


def allowed_file(filename):
    """Check if file extension is allowed"""
    allowed_extensions = {'pdf', 'docx', 'doc', 'txt'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def job_to_dict(job):
    """Convert Job model to dictionary"""
    return {
        'id': job.id,
        'job_title': job.job_title,
        'job_description': job.job_description,
        'department': job.department,
        'required_skills': job.required_skills,
        'desired_skills': job.desired_skills,
        'min_experience_years': job.min_experience_years,
        'created_at': job.created_at.isoformat(),
        'status': job.status
    }


def evaluation_to_dict(evaluation):
    """Convert Evaluation model to dictionary"""
    return {
        'id': evaluation.id,
        'job_id': evaluation.job_id,
        'job_title': evaluation.job_title,
        'total_candidates': evaluation.total_candidates,
        'created_at': evaluation.created_at.isoformat(),
        'status': evaluation.status,
        'shortlist': evaluation.shortlist if evaluation.shortlist else []
    }


# ============================================================================
# API ENDPOINTS
# ============================================================================

# ─── Health Check ───────────────────────────────────────────────────────
@app.route('/health', methods=['GET'])
def health():
    """Check if API is running and database is connected"""
    try:
        session = get_session()
        session.execute('SELECT 1')
        session.close()
        db_status = 'connected'
    except Exception as e:
        db_status = f'error: {str(e)}'

    return jsonify({
        'status': 'ok',
        'message': 'HR Resume Shortlisting Agent API',
        'version': '1.0.0',
        'database': db_status,
        'timestamp': datetime.utcnow().isoformat()
    }), 200


# ─── Job Management ─────────────────────────────────────────────────────
@app.route('/api/jobs', methods=['POST'])
def create_job():
    """Create a new job description"""
    session = None
    try:
        data = request.json
        if not data.get('job_title') or not data.get('job_description'):
            return jsonify({'error': 'job_title and job_description required'}), 400

        session = get_session()
        job_id = generate_id('JOB')

        job = Job(
            id=job_id,
            job_title=data.get('job_title'),
            job_description=data.get('job_description'),
            department=data.get('department', 'General'),
            required_skills=data.get('required_skills', []),
            desired_skills=data.get('desired_skills', []),
            min_experience_years=data.get('min_experience_years', 0),
            status='active'
        )

        session.add(job)
        session.commit()

        return jsonify(job_to_dict(job)), 201

    except Exception as e:
        if session:
            session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all jobs"""
    session = None
    try:
        session = get_session()
        jobs = session.query(Job).all()

        return jsonify({
            'total': len(jobs),
            'jobs': [job_to_dict(j) for j in jobs]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job(job_id):
    """Get specific job"""
    session = None
    try:
        session = get_session()
        job = session.query(Job).filter(Job.id == job_id).first()

        if not job:
            return jsonify({'error': 'Job not found'}), 404

        return jsonify(job_to_dict(job)), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


# ─── Resume Upload & Evaluation ──────────────────────────────────────────
@app.route('/api/evaluations', methods=['POST'])
def start_evaluation():
    """Start evaluation with resumes"""
    session = None
    try:
        job_id = request.form.get('job_id')
        job_title = request.form.get('job_title', 'Unknown Position')
        job_description = request.form.get('job_description', '')

        if not job_description:
            return jsonify({'error': 'job_description required'}), 400

        if 'resumes' not in request.files:
            return jsonify({'error': 'No resume files provided'}), 400

        files = request.files.getlist('resumes')
        if not files:
            return jsonify({'error': 'At least one resume required'}), 400

        eval_id = generate_id('EVAL')

        # Save uploaded files
        resume_texts = {}
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)

                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        resume_texts[filename] = f.read()
                except Exception as e:
                    return jsonify({'error': f'Failed to read {filename}: {str(e)}'}), 400

        if not resume_texts:
            return jsonify({'error': 'No valid resume files'}), 400

        # Run AI evaluation
        try:
            agent = HRShortlistingAgent()
            evaluation_results = agent.evaluate_candidates(
                job_description=job_description,
                resumes=resume_texts
            )
        except Exception as e:
            return jsonify({'error': f'Evaluation failed: {str(e)}'}), 500

        # Save to database
        session = get_session()

        evaluation = Evaluation(
            id=eval_id,
            job_id=job_id or 'UNKNOWN',
            job_title=job_title,
            total_candidates=len(resume_texts),
            status='completed',
            shortlist=evaluation_results.get('shortlist', [])
        )

        session.add(evaluation)
        session.commit()

        # Also save to file for backup
        result_file = os.path.join(
            app.config['RESULTS_FOLDER'],
            f"{eval_id}_results.json"
        )
        with open(result_file, 'w') as f:
            json.dump(evaluation_to_dict(evaluation), f, indent=2)

        result = evaluation_to_dict(evaluation)
        return jsonify(result), 201

    except Exception as e:
        if session:
            session.rollback()
        return jsonify({'error': f'Evaluation failed: {str(e)}'}), 500
    finally:
        if session:
            session.close()


@app.route('/api/evaluations', methods=['GET'])
def list_evaluations():
    """List all evaluations"""
    session = None
    try:
        session = get_session()
        evaluations = session.query(Evaluation).order_by(Evaluation.created_at.desc()).all()

        return jsonify({
            'total': len(evaluations),
            'evaluations': [evaluation_to_dict(e) for e in evaluations]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


@app.route('/api/evaluations/<eval_id>', methods=['GET'])
def get_evaluation(eval_id):
    """Get evaluation details"""
    session = None
    try:
        session = get_session()
        evaluation = session.query(Evaluation).filter(Evaluation.id == eval_id).first()

        if not evaluation:
            return jsonify({'error': 'Evaluation not found'}), 404

        return jsonify(evaluation_to_dict(evaluation)), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


# ─── HR Score Override ───────────────────────────────────────────────────
@app.route('/api/evaluations/<eval_id>/override', methods=['POST'])
def override_score(eval_id):
    """Record HR score override"""
    session = None
    try:
        session = get_session()
        evaluation = session.query(Evaluation).filter(Evaluation.id == eval_id).first()

        if not evaluation:
            return jsonify({'error': 'Evaluation not found'}), 404

        data = request.json
        candidate_id = data.get('candidate_id')
        dimension = data.get('dimension')
        new_score = data.get('new_score')
        reason = data.get('reason')

        if not all([candidate_id, dimension, new_score, reason]):
            return jsonify({'error': 'Missing required fields'}), 400

        shortlist = evaluation.shortlist or []

        # Find and update candidate
        for candidate in shortlist:
            if candidate['candidate_id'] == candidate_id:
                for score in candidate['scores']:
                    if score['dimension'] == dimension:
                        old_score = score['score']
                        score['score'] = new_score

                        if 'overrides' not in candidate:
                            candidate['overrides'] = []

                        candidate['overrides'].append({
                            'dimension': dimension,
                            'original_score': old_score,
                            'new_score': new_score,
                            'reason': reason,
                            'timestamp': datetime.utcnow().isoformat(),
                            'overridden_by': 'HR Team'
                        })

                        # Recalculate weighted total
                        candidate['weighted_total'] = sum(
                            s['score'] * s['weight']
                            for s in candidate['scores']
                        )

                        # Update recommendation
                        if candidate['weighted_total'] >= 8.5:
                            candidate['recommendation'] = 'HIRE'
                        elif candidate['weighted_total'] >= 6.5:
                            candidate['recommendation'] = 'MAYBE'
                        else:
                            candidate['recommendation'] = 'REJECT'

                        # Save override to database
                        override = ScoreOverride(
                            id=generate_id('OVERRIDE'),
                            evaluation_id=eval_id,
                            candidate_id=candidate_id,
                            dimension=dimension,
                            original_score=old_score,
                            new_score=new_score,
                            reason=reason
                        )
                        session.add(override)

                        # Update evaluation shortlist
                        evaluation.shortlist = shortlist
                        session.commit()

                        # Save backup to file
                        result_file = os.path.join(
                            app.config['RESULTS_FOLDER'],
                            f"{eval_id}_results.json"
                        )
                        with open(result_file, 'w') as f:
                            json.dump(evaluation_to_dict(evaluation), f, indent=2)

                        return jsonify({
                            'message': 'Override recorded',
                            'override': {
                                'dimension': dimension,
                                'old_score': old_score,
                                'new_score': new_score,
                                'reason': reason,
                                'timestamp': datetime.utcnow().isoformat()
                            }
                        }), 200

        return jsonify({'error': 'Candidate or dimension not found'}), 404

    except Exception as e:
        if session:
            session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


# ─── Export Report ──────────────────────────────────────────────────────
@app.route('/api/evaluations/<eval_id>/export', methods=['GET'])
def export_evaluation(eval_id):
    """Export evaluation as JSON"""
    session = None
    try:
        session = get_session()
        evaluation = session.query(Evaluation).filter(Evaluation.id == eval_id).first()

        if not evaluation:
            return jsonify({'error': 'Evaluation not found'}), 404

        return jsonify(evaluation_to_dict(evaluation)), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if session:
            session.close()


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# RUN
# ============================================================================

if __name__ == '__main__':
    print("\nHR RESUME SHORTLISTING AGENT - REST API (PostgreSQL)")
    print("=" * 55)
    print("API running on http://localhost:8000")
    print("Frontend: http://localhost:3000")
    print("Database: PostgreSQL (configured via DATABASE_URL)")
    print("\nEndpoints:")
    print("  GET  /health")
    print("  POST /api/jobs")
    print("  GET  /api/jobs")
    print("  POST /api/evaluations")
    print("  GET  /api/evaluations")
    print("  GET  /api/evaluations/<id>")
    print("  POST /api/evaluations/<id>/override")
    print("  GET  /api/evaluations/<id>/export")
    print("=" * 55 + "\n")

    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 8000)),
        debug=False,
        threaded=True
    )
