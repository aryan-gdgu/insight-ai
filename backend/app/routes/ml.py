"""
InsightAI Machine Learning Dedicated Endpoints
Provides real-time NLP inference for:
- Full Pipeline (Spam, Sentiment, Emotion, Category, Priority, Topic Clustering)
- Sentiment Analysis
- Emotion Detection
- Category Classification
- Priority Prediction
- AI Topic Clusters & Insights
"""
from typing import Dict, Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.session import get_db
from app.models.entities import Feedback, FeedbackPrediction
from app.schemas.all_schemas import (
    MLPredictRequest, MLSentimentRequest, MLEmotionRequest,
    MLClassifyRequest, MLPriorityRequest
)
from app.ml.inference import ml_engine
from app.ml.summarizer import ai_recommender

router = APIRouter(prefix="/ml", tags=["Machine Learning"])

@router.post("/predict")
def predict_feedback(req: MLPredictRequest):
    """Executes full multi-task NLP inference pipeline."""
    res = ml_engine.predict_full_pipeline(
        title=req.title,
        description=req.description,
        rating=req.rating
    )
    return res

@router.post("/sentiment")
def predict_sentiment(req: MLSentimentRequest):
    """Sentiment classification into Positive, Negative, Neutral with confidence."""
    return ml_engine.predict_sentiment(req.text)

@router.post("/emotion")
def predict_emotion(req: MLEmotionRequest):
    """Emotion detection (Anger, Happiness, Sadness, Frustration, Disappointment, Satisfaction)."""
    return ml_engine.predict_emotion(req.text)

@router.post("/classify")
def classify_category(req: MLClassifyRequest):
    """Automatic category classification."""
    return ml_engine.predict_category(req.text)

@router.post("/priority")
def predict_priority(req: MLPriorityRequest):
    """Supervised priority prediction using text, rating, sentiment, and category."""
    return ml_engine.predict_priority(
        text=req.text,
        rating=req.rating,
        sentiment=req.sentiment,
        category=req.category
    )

@router.get("/insights")
def get_ml_insights(db: Session = Depends(get_db)):
    """
    Returns active topic clusters, semantic keyword patterns, and
    empirically-derived AI recommendations.
    """
    # Fetch recent feedback records with predictions
    records = db.query(Feedback).join(Feedback.prediction).order_by(desc(Feedback.created_at)).limit(100).all()
    
    items_data = []
    for r in records:
        pred = r.prediction
        items_data.append({
            "title": r.title,
            "description": r.description,
            "category": r.category,
            "rating": r.rating,
            "sentiment": pred.sentiment if pred else "Neutral",
            "emotion": pred.emotion if pred else "Satisfaction",
            "priority": pred.priority if pred else "Medium"
        })

    # Generate batch summary and actionable recommendations
    batch_summary = ai_recommender.generate_batch_summary(items_data, timeframe="current quarter")
    recommendations = ai_recommender.generate_recommendations(items_data)

    # Extract clusters from metadata
    clusters = ml_engine.metadata.get("models", {}).get("topic_modeling", {}).get("clusters", [])

    return {
        "model_version": ml_engine.metadata.get("version", "1.0.0"),
        "trained_at": ml_engine.metadata.get("trained_at"),
        "clusters": clusters,
        "executive_summary": batch_summary,
        "recommendations": recommendations
    }
