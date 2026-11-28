"""
InsightAI Pydantic Schemas
Strict request validation and secure serialized response schemas.
Passwords and sensitive data are strictly excluded from all public output models.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

# -------------------------------------------------------------
# User & Auth Schemas
# -------------------------------------------------------------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=100)
    role: Optional[str] = "Customer"  # Admin, Support Agent, Customer

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    password: Optional[str] = None

# -------------------------------------------------------------
# Prediction Schemas
# -------------------------------------------------------------
class FeedbackPredictionOut(BaseModel):
    sentiment: str
    sentiment_confidence: float
    sentiment_probabilities: Optional[Dict[str, float]] = None
    emotion: str
    emotion_confidence: float
    predicted_category: str
    category_confidence: float
    priority: str
    priority_confidence: float
    is_spam: bool
    spam_confidence: float
    is_duplicate: bool
    topic_cluster_id: int
    topic_theme: str
    model_version: str

    class Config:
        from_attributes = True

# -------------------------------------------------------------
# Note & Assignment Schemas
# -------------------------------------------------------------
class InternalNoteCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    is_private: bool = True

class InternalNoteOut(BaseModel):
    id: int
    content: str
    is_private: bool
    created_at: datetime
    author_name: Optional[str] = None

    class Config:
        from_attributes = True

class AgentOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    department: str
    tier: str
    is_available: bool
    active_ticket_count: int

    class Config:
        from_attributes = True

class FeedbackAssignmentCreate(BaseModel):
    agent_id: int
    notes: Optional[str] = None

class StatusHistoryOut(BaseModel):
    id: int
    old_status: Optional[str] = None
    new_status: str
    comment: Optional[str] = None
    created_at: datetime
    changed_by_name: Optional[str] = None

    class Config:
        from_attributes = True

# -------------------------------------------------------------
# Feedback Schemas
# -------------------------------------------------------------
class FeedbackCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100)
    customer_email: EmailStr
    rating: int = Field(..., ge=1, le=5)
    category: str = Field(..., min_length=2, max_length=100)
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=5, max_length=5000)
    attachment_url: Optional[str] = None

class FeedbackStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(Pending|Under Review|In Progress|Resolved|Closed)$")
    comment: Optional[str] = None

class FeedbackUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    status: Optional[str] = None

class FeedbackOut(BaseModel):
    id: int
    tracking_id: str
    customer_name: str
    customer_email: str
    rating: int
    category: str
    title: str
    description: str
    attachment_url: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    prediction: Optional[FeedbackPredictionOut] = None
    assigned_agent: Optional[str] = None
    internal_notes: Optional[List[InternalNoteOut]] = []
    status_history: Optional[List[StatusHistoryOut]] = []

    class Config:
        from_attributes = True

class PaginatedFeedbackOut(BaseModel):
    items: List[FeedbackOut]
    total: int
    page: int
    page_size: int
    total_pages: int

# -------------------------------------------------------------
# Standalone ML API Schemas
# -------------------------------------------------------------
class MLPredictRequest(BaseModel):
    title: str
    description: str
    rating: int = 3
    category: Optional[str] = "General"

class MLSentimentRequest(BaseModel):
    text: str

class MLEmotionRequest(BaseModel):
    text: str

class MLClassifyRequest(BaseModel):
    text: str

class MLPriorityRequest(BaseModel):
    text: str
    rating: int
    sentiment: str = "Neutral"
    category: str = "General"

# -------------------------------------------------------------
# Analytics & Insights Schemas
# -------------------------------------------------------------
class KPICardsOut(BaseModel):
    total_feedback: int
    positive_feedback: int
    negative_feedback: int
    neutral_feedback: int
    average_rating: float
    pending_complaints: int
    resolved_complaints: int
    ai_sentiment_confidence: float

class SentimentPieItem(BaseModel):
    name: str
    value: int
    color: str

class TrendItem(BaseModel):
    date: str
    total: int
    positive: int
    negative: int
    neutral: int

class CategoryBreakdownItem(BaseModel):
    category: str
    count: int
    avg_rating: float

class RatingDistributionItem(BaseModel):
    rating: int
    count: int

class PriorityBreakdownItem(BaseModel):
    priority: str
    count: int
    color: str

class AIRecommendationOut(BaseModel):
    id: str
    title: str
    category: str
    urgency: str
    impact: str
    evidence: str
    recommendation: str
    is_ai_generated: bool = True
    status: str = "Recommended"

class DashboardSummaryOut(BaseModel):
    kpis: KPICardsOut
    sentiment_distribution: List[SentimentPieItem]
    weekly_trends: List[TrendItem]
    monthly_trends: List[TrendItem]
    category_distribution: List[CategoryBreakdownItem]
    rating_distribution: List[RatingDistributionItem]
    priority_breakdown: List[PriorityBreakdownItem]
    recent_feedback: List[FeedbackOut]
    ai_recommendations: List[AIRecommendationOut]
    critical_alerts: List[Dict[str, Any]]
