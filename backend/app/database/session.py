"""
InsightAI Database Session Configuration
Supports PostgreSQL and SQLite development fallback with connection pooling.
"""
import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

logger = logging.getLogger(__name__)

database_url = settings.DATABASE_URL

# Handle SQLite vs PostgreSQL engine arguments
connect_args = {}
if database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    engine = create_engine(database_url, connect_args=connect_args)
else:
    engine = create_engine(
        database_url,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initializes schema and tables."""
    from app.models.entities import (
        User, Feedback, FeedbackPrediction, Category, SupportAgent,
        FeedbackAssignment, InternalNote, FeedbackStatusHistory,
        AIInsight, ModelVersion, AuditLog
    )
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
