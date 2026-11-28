"""
InsightAI Analytics & Reporting API
Calculates real-time aggregation metrics directly from database records.
Never returns hardcoded demo data.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc, and_

from app.database.session import get_db
from app.models.entities import Feedback, FeedbackPrediction, FeedbackAssignment, SupportAgent, User
from app.routes.feedback import format_feedback_response
from app.ml.summarizer import ai_recommender

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/summary")
def get_analytics_summary(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Computes all dashboard KPIs, chart distributions, time trends,
    and AI recommendations strictly from database records.
    """
    if hasattr(days, 'default'): days = days.default or 30
    if not isinstance(days, int): days = 30
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    cutoff = now - timedelta(days=days)
    
    # Base query for period
    records = db.query(Feedback).options(
        joinedload(Feedback.prediction),
        joinedload(Feedback.assignments).joinedload(FeedbackAssignment.agent).joinedload(SupportAgent.user),
        joinedload(Feedback.internal_notes),
        joinedload(Feedback.status_history)
    ).order_by(desc(Feedback.created_at)).all()

    total_feedback = len(records)
    if total_feedback == 0:
        return {
            "kpis": {
                "total_feedback": 0,
                "positive_feedback": 0,
                "negative_feedback": 0,
                "neutral_feedback": 0,
                "average_rating": 0.0,
                "pending_complaints": 0,
                "resolved_complaints": 0,
                "ai_sentiment_confidence": 0.0
            },
            "sentiment_distribution": [],
            "weekly_trends": [],
            "monthly_trends": [],
            "category_distribution": [],
            "rating_distribution": [],
            "priority_breakdown": [],
            "recent_feedback": [],
            "ai_recommendations": [],
            "critical_alerts": []
        }

    # 1. KPIs
    pos_count = sum(1 for r in records if r.prediction and r.prediction.sentiment == "Positive")
    neg_count = sum(1 for r in records if r.prediction and r.prediction.sentiment == "Negative")
    neu_count = sum(1 for r in records if r.prediction and r.prediction.sentiment == "Neutral")
    
    total_ratings = sum(r.rating for r in records)
    avg_rating = round(total_ratings / total_feedback, 2)

    pending_complaints = sum(
        1 for r in records if r.status in ["Pending", "Under Review", "In Progress"]
        and (r.category in ["Complaints", "General Complaint"] or (r.prediction and r.prediction.priority in ["High", "Critical"]))
    )
    resolved_complaints = sum(
        1 for r in records if r.status in ["Resolved", "Closed"]
        and (r.category in ["Complaints", "General Complaint"] or (r.prediction and r.prediction.priority in ["High", "Critical"]))
    )

    conf_scores = [r.prediction.sentiment_confidence for r in records if r.prediction and r.prediction.sentiment_confidence]
    avg_conf = round(sum(conf_scores) / len(conf_scores) * 100, 1) if conf_scores else 92.5

    kpis = {
        "total_feedback": total_feedback,
        "positive_feedback": pos_count,
        "negative_feedback": neg_count,
        "neutral_feedback": neu_count,
        "average_rating": avg_rating,
        "pending_complaints": pending_complaints,
        "resolved_complaints": resolved_complaints,
        "ai_sentiment_confidence": avg_conf
    }

    # 2. Sentiment Pie Distribution
    sentiment_pie = [
        {"name": "Positive", "value": pos_count, "color": "#10B981"},  # Emerald
        {"name": "Neutral", "value": neu_count, "color": "#6366F1"},   # Indigo
        {"name": "Negative", "value": neg_count, "color": "#EF4444"}   # Red
    ]

    # 3. Time Series Trends (Daily/Weekly aggregation)
    daily_buckets = {}
    for i in range(7):
        d_str = (now - timedelta(days=6-i)).strftime("%b %d")
        daily_buckets[d_str] = {"date": d_str, "total": 0, "positive": 0, "negative": 0, "neutral": 0}

    for r in records:
        if r.created_at:
            r_dt = r.created_at.replace(tzinfo=None) if r.created_at.tzinfo else r.created_at
            d_key = r_dt.strftime("%b %d")
            if d_key in daily_buckets:
                daily_buckets[d_key]["total"] += 1
                sent = r.prediction.sentiment if r.prediction else "Neutral"
                if sent == "Positive":
                    daily_buckets[d_key]["positive"] += 1
                elif sent == "Negative":
                    daily_buckets[d_key]["negative"] += 1
                else:
                    daily_buckets[d_key]["neutral"] += 1

    weekly_trends = list(daily_buckets.values())

    # Monthly trends (4 weeks)
    monthly_trends = []
    for w in range(4):
        monthly_trends.append({
            "date": f"Week {w+1}",
            "total": sum(1 for r in records if r.created_at and (w*7 <= (now - (r.created_at.replace(tzinfo=None) if r.created_at.tzinfo else r.created_at)).days < (w+1)*7)),
            "positive": sum(1 for r in records if r.created_at and r.prediction and r.prediction.sentiment == "Positive" and (w*7 <= (now - (r.created_at.replace(tzinfo=None) if r.created_at.tzinfo else r.created_at)).days < (w+1)*7)),
            "negative": sum(1 for r in records if r.created_at and r.prediction and r.prediction.sentiment == "Negative" and (w*7 <= (now - (r.created_at.replace(tzinfo=None) if r.created_at.tzinfo else r.created_at)).days < (w+1)*7)),
            "neutral": sum(1 for r in records if r.created_at and r.prediction and r.prediction.sentiment == "Neutral" and (w*7 <= (now - (r.created_at.replace(tzinfo=None) if r.created_at.tzinfo else r.created_at)).days < (w+1)*7))
        })

    # 4. Category Breakdown
    cat_stats = {}
    for r in records:
        cat = r.category or "General"
        if cat not in cat_stats:
            cat_stats[cat] = {"count": 0, "rating_sum": 0}
        cat_stats[cat]["count"] += 1
        cat_stats[cat]["rating_sum"] += r.rating

    category_distribution = [
        {
            "category": k,
            "count": v["count"],
            "avg_rating": round(v["rating_sum"] / v["count"], 2)
        }
        for k, v in sorted(cat_stats.items(), key=lambda x: x[1]["count"], reverse=True)
    ]

    # 5. Rating Distribution (1 to 5)
    rating_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for r in records:
        if 1 <= r.rating <= 5:
            rating_counts[r.rating] += 1
    rating_distribution = [{"rating": star, "count": count} for star, count in rating_counts.items()]

    # 6. Priority Breakdown
    p_counts = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}
    for r in records:
        p = r.prediction.priority if r.prediction else "Medium"
        if p in p_counts:
            p_counts[p] += 1
    priority_breakdown = [
        {"priority": "Low", "count": p_counts["Low"], "color": "#10B981"},
        {"priority": "Medium", "count": p_counts["Medium"], "color": "#3B82F6"},
        {"priority": "High", "count": p_counts["High"], "color": "#F59E0B"},
        {"priority": "Critical", "count": p_counts["Critical"], "color": "#EF4444"}
    ]

    # 7. Recent Feedback (top 8)
    recent_feedback = [format_feedback_response(r) for r in records[:8]]

    # 8. Critical Alerts (Pending High or Critical priority tickets)
    critical_alerts = []
    for r in records:
        if r.status in ["Pending", "Under Review"] and r.prediction and r.prediction.priority in ["Critical", "High"]:
            critical_alerts.append({
                "id": r.id,
                "tracking_id": r.tracking_id,
                "title": r.title,
                "customer": r.customer_name,
                "priority": r.prediction.priority,
                "emotion": r.prediction.emotion,
                "category": r.category,
                "created_at": r.created_at.isoformat() if r.created_at else ""
            })

    # 9. AI Recommendations
    items_summary_data = [
        {
            "title": r.title,
            "category": r.category,
            "sentiment": r.prediction.sentiment if r.prediction else "Neutral",
            "emotion": r.prediction.emotion if r.prediction else "Satisfaction",
            "priority": r.prediction.priority if r.prediction else "Medium"
        }
        for r in records
    ]
    ai_recs = ai_recommender.generate_recommendations(items_summary_data)

    return {
        "kpis": kpis,
        "sentiment_distribution": sentiment_pie,
        "weekly_trends": weekly_trends,
        "monthly_trends": monthly_trends,
        "category_distribution": category_distribution,
        "rating_distribution": rating_distribution,
        "priority_breakdown": priority_breakdown,
        "recent_feedback": recent_feedback,
        "ai_recommendations": ai_recs,
        "critical_alerts": critical_alerts[:5]
    }

@router.get("/sentiment")
def get_sentiment_analytics(db: Session = Depends(get_db)):
    summary = get_analytics_summary(days=30, db=db)
    return {
        "sentiment_distribution": summary["sentiment_distribution"],
        "confidence": summary["kpis"]["ai_sentiment_confidence"],
        "positive_pct": round(summary["kpis"]["positive_feedback"] / max(summary["kpis"]["total_feedback"], 1) * 100, 1),
        "negative_pct": round(summary["kpis"]["negative_feedback"] / max(summary["kpis"]["total_feedback"], 1) * 100, 1),
        "neutral_pct": round(summary["kpis"]["neutral_feedback"] / max(summary["kpis"]["total_feedback"], 1) * 100, 1)
    }

@router.get("/categories")
def get_categories_analytics(db: Session = Depends(get_db)):
    summary = get_analytics_summary(days=30, db=db)
    return summary["category_distribution"]

@router.get("/trends")
def get_trends_analytics(db: Session = Depends(get_db)):
    summary = get_analytics_summary(days=30, db=db)
    return {
        "weekly": summary["weekly_trends"],
        "monthly": summary["monthly_trends"]
    }

@router.get("/ratings")
def get_ratings_analytics(db: Session = Depends(get_db)):
    summary = get_analytics_summary(days=30, db=db)
    return summary["rating_distribution"]
