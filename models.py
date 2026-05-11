"""
Database Models for HR Resume Shortlisting Agent
SQLAlchemy ORM models for PostgreSQL
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime, Integer, Float, JSON, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import os
import json

Base = declarative_base()


class Job(Base):
    """Job Description Model"""
    __tablename__ = 'jobs'

    id = Column(String(50), primary_key=True)
    job_title = Column(String(255), nullable=False)
    job_description = Column(Text, nullable=False)
    department = Column(String(100))
    required_skills = Column(JSON, default=[])
    desired_skills = Column(JSON, default=[])
    min_experience_years = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default='active')

    evaluations = relationship('Evaluation', back_populates='job')


class Evaluation(Base):
    """Evaluation Model"""
    __tablename__ = 'evaluations'

    id = Column(String(50), primary_key=True)
    job_id = Column(String(50), ForeignKey('jobs.id'), nullable=False)
    job_title = Column(String(255), nullable=False)
    total_candidates = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default='completed')
    shortlist = Column(JSON, default=[])

    job = relationship('Job', back_populates='evaluations')
    overrides = relationship('ScoreOverride', back_populates='evaluation')


class ScoreOverride(Base):
    """Score Override Model - Audit Trail"""
    __tablename__ = 'score_overrides'

    id = Column(String(50), primary_key=True)
    evaluation_id = Column(String(50), ForeignKey('evaluations.id'), nullable=False)
    candidate_id = Column(String(50), nullable=False)
    dimension = Column(String(100), nullable=False)
    original_score = Column(Float)
    new_score = Column(Float, nullable=False)
    reason = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    overridden_by = Column(String(100), default='HR Team')

    evaluation = relationship('Evaluation', back_populates='overrides')


def get_db_url():
    """Get database URL from environment or use SQLite for development"""
    db_url = os.getenv('DATABASE_URL')
    if db_url:
        # Render uses postgresql:// but SQLAlchemy 2.0+ needs postgresql+psycopg2://
        if db_url.startswith('postgresql://'):
            db_url = db_url.replace('postgresql://', 'postgresql+psycopg2://', 1)
        return db_url
    # Fallback to SQLite for local development
    return 'sqlite:///./hr_agent.db'


def init_db():
    """Initialize database"""
    db_url = get_db_url()
    engine = create_engine(db_url, echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get database session"""
    engine = init_db()
    Session = sessionmaker(bind=engine)
    return Session()


if __name__ == '__main__':
    init_db()
    print("Database initialized successfully!")
