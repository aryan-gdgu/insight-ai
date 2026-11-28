"""
InsightAI Relational Database Models (SQLAlchemy)
11 core relational tables supporting high-throughput feedback, ML predictions,
support agent routing, audit logs, and analytics.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime,
    ForeignKey, JSON, Enum, Index
)
from sqlalchemy.orm import relationship
from app.database.session import Base

def generate_tracking_id() -> str:
    """Generates user-friendly unique tracking ID like FB-A8B9C1."""
    return f"FB-{uuid.uuid4().hex[:6].upper()}"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="Customer", nullable=False)  # Admin, Support Agent, Customer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    support_profile = relationship("SupportAgent", back_populates="user", uselist=False)
    notes_authored = relationship("InternalNote", back_populates="author")
    audit_logs = relationship("AuditLog", back_populates="user")

class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    tracking_id = Column(String(32), unique=True, index=True, default=generate_tracking_id, nullable=False)
    customer_name = Column(String(255), nullable=False)
    customer_email = Column(String(255), index=True, nullable=False)
    rating = Column(Integer, nullable=False)  # 1 to 5
    category = Column(String(100), nullable=False)  # User-selected category
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    attachment_url = Column(String(500), nullable=True)
    status = Column(String(50), default="Pending", index=True, nullable=False)  # Pending, Under Review, In Progress, Resolved, Closed
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    prediction = relationship("FeedbackPrediction", back_populates="feedback", uselist=False, cascade="all, delete-orphan")
    assignments = relationship("FeedbackAssignment", back_populates="feedback", cascade="all, delete-orphan")
    internal_notes = relationship("InternalNote", back_populates="feedback", cascade="all, delete-orphan")
    status_history = relationship("FeedbackStatusHistory", back_populates="feedback", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_feedback_status_created", "status", "created_at"),
        Index("idx_feedback_rating_category", "rating", "category"),
    )

class FeedbackPrediction(Base):
    """
    Stored separately from original customer submission so models can be re-run
    or retrained without corrupting customer source data.
    """
    __tablename__ = "feedback_predictions"

    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedback.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # ML Sentiment
    sentiment = Column(String(50), index=True, nullable=False)  # Positive, Negative, Neutral
    sentiment_confidence = Column(Float, nullable=False)
    sentiment_probabilities = Column(JSON, nullable=True)
    
    # ML Emotion
    emotion = Column(String(50), index=True, nullable=False)  # Anger, Happiness, Sadness, Frustration, Disappointment, Satisfaction
    emotion_confidence = Column(Float, nullable=False)
    
    # ML Automatic Classification
    predicted_category = Column(String(100), index=True, nullable=False)
    category_confidence = Column(Float, nullable=False)
    
    # ML Supervised Priority
    priority = Column(String(50), index=True, nullable=False)  # Low, Medium, High, Critical
    priority_confidence = Column(Float, nullable=False)
    
    # ML Spam & Duplicate
    is_spam = Column(Boolean, default=False, index=True)
    spam_confidence = Column(Float, default=0.0)
    is_duplicate = Column(Boolean, default=False)
    
    # Topic Modeling & Clustering
    topic_cluster_id = Column(Integer, default=0)
    topic_theme = Column(String(100), default="General Feedback")
    
    # Versioning
    model_version = Column(String(50), default="1.0.0")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    feedback = relationship("Feedback", back_populates="prediction")

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class SupportAgent(Base):
    __tablename__ = "support_agents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    department = Column(String(100), default="Customer Support")
    tier = Column(String(50), default="Tier 1")  # Tier 1, Tier 2, Escalation
    is_available = Column(Boolean, default=True)
    active_ticket_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="support_profile")
    assignments = relationship("FeedbackAssignment", back_populates="agent")

class FeedbackAssignment(Base):
    __tablename__ = "feedback_assignments"

    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)
    agent_id = Column(Integer, ForeignKey("support_agents.id", ondelete="CASCADE"), nullable=False)
    assigned_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    status = Column(String(50), default="Assigned")
    notes = Column(Text, nullable=True)

    # Relationships
    feedback = relationship("Feedback", back_populates="assignments")
    agent = relationship("SupportAgent", back_populates="assignments")

class InternalNote(Base):
    __tablename__ = "internal_notes"

    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_private = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    feedback = relationship("Feedback", back_populates="internal_notes")
    author = relationship("User", back_populates="notes_authored")

class FeedbackStatusHistory(Base):
    __tablename__ = "feedback_status_history"

    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)
    old_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=False)
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    comment = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    feedback = relationship("Feedback", back_populates="status_history")

class AIInsight(Base):
    __tablename__ = "ai_insights"

    id = Column(Integer, primary_key=True, index=True)
    insight_type = Column(String(50), index=True, nullable=False)  # summary, recommendation, trend, alert
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    metrics_snapshot = Column(JSON, nullable=True)
    recommendation = Column(Text, nullable=True)
    is_actionable = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_tag = Column(String(50), unique=True, nullable=False)
    model_type = Column(String(100), nullable=False)
    accuracy = Column(Float, nullable=False)
    macro_f1 = Column(Float, nullable=False)
    precision = Column(Float, nullable=False)
    recall = Column(Float, nullable=False)
    training_samples = Column(Integer, nullable=False)
    artifacts_path = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(String(100), nullable=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="audit_logs")
