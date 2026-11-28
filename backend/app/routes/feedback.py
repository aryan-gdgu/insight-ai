"""
InsightAI Feedback API Endpoints
Manages feedback lifecycle, real-time ML inference integration, support agent assignment,
status progression, internal team notes, and CSV reporting.
"""
import csv
import io
from typing import Optional, List
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, desc, asc

from app.database.session import get_db
from app.models.entities import (
    Feedback, FeedbackPrediction, FeedbackStatusHistory,
    FeedbackAssignment, InternalNote, SupportAgent, User, AuditLog
)
from app.schemas.all_schemas import (
    FeedbackCreate, FeedbackOut, PaginatedFeedbackOut,
    FeedbackStatusUpdate, FeedbackUpdate, FeedbackAssignmentCreate,
    InternalNoteCreate, InternalNoteOut, StatusHistoryOut, AgentOut
)
from app.ml.inference import ml_engine
from app.routes.deps import get_current_user, require_role

router = APIRouter(prefix="/feedback", tags=["Feedback"])

def format_feedback_response(fb: Feedback) -> dict:
    assigned_name = None
    if fb.assignments:
        latest_assign = fb.assignments[-1]
        if latest_assign.agent and latest_assign.agent.user:
            assigned_name = latest_assign.agent.user.full_name

    notes = []
    for n in fb.internal_notes:
        author_name = n.author.full_name if n.author else "Staff"
        notes.append({
            "id": n.id,
            "content": n.content,
            "is_private": n.is_private,
            "created_at": n.created_at,
            "author_name": author_name
        })

    history = []
    for h in fb.status_history:
        changer = "System"
        if h.changed_by:
            # We can lookup user name if loaded
            changer = f"User #{h.changed_by}"
        history.append({
            "id": h.id,
            "old_status": h.old_status,
            "new_status": h.new_status,
            "comment": h.comment,
            "created_at": h.created_at,
            "changed_by_name": changer
        })

    return {
        "id": fb.id,
        "tracking_id": fb.tracking_id,
        "customer_name": fb.customer_name,
        "customer_email": fb.customer_email,
        "rating": fb.rating,
        "category": fb.category,
        "title": fb.title,
        "description": fb.description,
        "attachment_url": fb.attachment_url,
        "status": fb.status,
        "created_at": fb.created_at,
        "updated_at": fb.updated_at,
        "prediction": fb.prediction,
        "assigned_agent": assigned_name,
        "internal_notes": notes,
        "status_history": history
    }

@router.post("", response_model=FeedbackOut, status_code=status.HTTP_201_CREATED)
def submit_feedback(fb_in: FeedbackCreate, db: Session = Depends(get_db)):
    """
    Submits new feedback from customer portal or API.
    Performs real ML inference and saves predictions separately from original submission.
    """
    # Fetch recent feedback descriptions for duplicate detection
    recent_texts = [
        r[0] for r in db.query(Feedback.description).order_by(desc(Feedback.id)).limit(80).all()
    ]

    # Run ML Multi-Task Inference Pipeline
    ml_res = ml_engine.predict_full_pipeline(
        title=fb_in.title,
        description=fb_in.description,
        rating=fb_in.rating,
        existing_texts=recent_texts
    )

    # Create original Feedback record
    new_feedback = Feedback(
        customer_name=fb_in.customer_name,
        customer_email=fb_in.customer_email.lower(),
        rating=fb_in.rating,
        category=fb_in.category,
        title=fb_in.title,
        description=fb_in.description,
        attachment_url=fb_in.attachment_url,
        status="Pending"
    )
    db.add(new_feedback)
    db.flush()  # Populates new_feedback.id

    # Create ML Prediction record
    prediction = FeedbackPrediction(
        feedback_id=new_feedback.id,
        sentiment=ml_res["sentiment"],
        sentiment_confidence=ml_res["sentiment_confidence"],
        sentiment_probabilities=ml_res["sentiment_probabilities"],
        emotion=ml_res["emotion"],
        emotion_confidence=ml_res["emotion_confidence"],
        predicted_category=ml_res["predicted_category"],
        category_confidence=ml_res["category_confidence"],
        priority=ml_res["priority"],
        priority_confidence=ml_res["priority_confidence"],
        is_spam=ml_res["is_spam"],
        spam_confidence=ml_res["spam_confidence"],
        is_duplicate=ml_res["is_duplicate"],
        topic_cluster_id=ml_res["topic_cluster_id"],
        topic_theme=ml_res["topic_theme"],
        model_version=ml_res["model_version"]
    )
    db.add(prediction)

    # Initial status history
    history = FeedbackStatusHistory(
        feedback_id=new_feedback.id,
        old_status=None,
        new_status="Pending",
        comment="Feedback received and processed through InsightAI ML pipeline."
    )
    db.add(history)
    db.commit()
    db.refresh(new_feedback)

    return format_feedback_response(new_feedback)

@router.get("", response_model=PaginatedFeedbackOut)
def list_feedback(
    page: int = 1,
    page_size: int = 15,
    search: Optional[str] = None,
    sentiment: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    db: Session = Depends(get_db)
):
    """
    Returns filtered, paginated feedback list with full joined ML predictions.
    """
    if hasattr(page, 'default'): page = page.default or 1
    if hasattr(page_size, 'default'): page_size = page_size.default or 15
    if not isinstance(sort_by, str): sort_by = "created_at"
    if not isinstance(sort_order, str): sort_order = "desc"
    query = db.query(Feedback).join(Feedback.prediction)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Feedback.title.ilike(search_pattern),
                Feedback.description.ilike(search_pattern),
                Feedback.customer_name.ilike(search_pattern),
                Feedback.customer_email.ilike(search_pattern),
                Feedback.tracking_id.ilike(search_pattern)
            )
        )

    if sentiment:
        query = query.filter(FeedbackPrediction.sentiment == sentiment)

    if priority:
        query = query.filter(FeedbackPrediction.priority == priority)

    if category:
        query = query.filter(Feedback.category == category)

    if status:
        query = query.filter(Feedback.status == status)

    # Sorting
    sort_column = getattr(Feedback, sort_by, Feedback.created_at)
    if sort_order == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    total = query.count()
    items = query.options(
        joinedload(Feedback.prediction),
        joinedload(Feedback.assignments).joinedload(FeedbackAssignment.agent).joinedload(SupportAgent.user),
        joinedload(Feedback.internal_notes).joinedload(InternalNote.author),
        joinedload(Feedback.status_history)
    ).offset((page - 1) * page_size).limit(page_size).all()

    formatted_items = [format_feedback_response(item) for item in items]
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    return {
        "items": formatted_items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }

@router.get("/export/csv")
def export_csv(
    sentiment: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Streams dynamic CSV file of filtered feedback records.
    """
    query = db.query(Feedback).join(Feedback.prediction)

    if sentiment:
        query = query.filter(FeedbackPrediction.sentiment == sentiment)
    if priority:
        query = query.filter(FeedbackPrediction.priority == priority)
    if category:
        query = query.filter(Feedback.category == category)
    if status:
        query = query.filter(Feedback.status == status)

    records = query.order_by(desc(Feedback.created_at)).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Feedback ID", "Tracking ID", "Customer Name", "Customer Email",
        "Rating", "Category", "Title", "Description", "Status",
        "Sentiment", "Sentiment Confidence", "Emotion", "Predicted Category",
        "Priority", "Is Spam", "Topic Theme", "Submitted At"
    ])

    for r in records:
        pred = r.prediction
        writer.writerow([
            r.id,
            r.tracking_id,
            r.customer_name,
            r.customer_email,
            r.rating,
            r.category,
            r.title,
            r.description.replace("\n", " "),
            r.status,
            pred.sentiment if pred else "",
            pred.sentiment_confidence if pred else "",
            pred.emotion if pred else "",
            pred.predicted_category if pred else "",
            pred.priority if pred else "",
            pred.is_spam if pred else False,
            pred.topic_theme if pred else "",
            r.created_at.isoformat() if r.created_at else ""
        ])

    output.seek(0)
    response = StreamingResponse(iter([output.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=insightai_feedback_export.csv"
    return response

@router.get("/tracking/{tracking_id}", response_model=FeedbackOut)
def track_feedback(tracking_id: str, db: Session = Depends(get_db)):
    """
    Customer portal public lookup for checking feedback status by tracking ID.
    """
    fb = db.query(Feedback).filter(Feedback.tracking_id == tracking_id.strip().upper()).first()
    if not fb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No feedback found with this tracking ID."
        )
    return format_feedback_response(fb)

@router.get("/{feedback_id}", response_model=FeedbackOut)
def get_feedback_detail(feedback_id: int, db: Session = Depends(get_db)):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback item not found."
        )
    return format_feedback_response(fb)

@router.patch("/{feedback_id}/status", response_model=FeedbackOut)
def update_feedback_status(
    feedback_id: int,
    status_in: FeedbackStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")

    old_status = fb.status
    fb.status = status_in.status
    fb.updated_at = datetime.now(timezone.utc)

    # Record history
    history = FeedbackStatusHistory(
        feedback_id=fb.id,
        old_status=old_status,
        new_status=status_in.status,
        changed_by=current_user.id,
        comment=status_in.comment or f"Status transitioned from {old_status} to {status_in.status}"
    )
    db.add(history)
    db.commit()
    db.refresh(fb)

    return format_feedback_response(fb)

@router.patch("/{feedback_id}", response_model=FeedbackOut)
def update_feedback(
    feedback_id: int,
    fb_update: FeedbackUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")

    if fb_update.title:
        fb.title = fb_update.title
    if fb_update.description:
        fb.description = fb_update.description
    if fb_update.category:
        fb.category = fb_update.category
    if fb_update.rating:
        fb.rating = fb_update.rating
    if fb_update.status:
        fb.status = fb_update.status

    fb.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(fb)
    return format_feedback_response(fb)

@router.post("/{feedback_id}/assign", response_model=FeedbackOut)
def assign_support_agent(
    feedback_id: int,
    assign_in: FeedbackAssignmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")

    agent = db.query(SupportAgent).filter(SupportAgent.id == assign_in.agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Support agent not found")

    assignment = FeedbackAssignment(
        feedback_id=fb.id,
        agent_id=agent.id,
        assigned_by=current_user.id,
        notes=assign_in.notes
    )
    db.add(assignment)

    # Update agent ticket count & update feedback status to In Progress
    agent.active_ticket_count += 1
    if fb.status == "Pending":
        fb.status = "In Progress"

    db.commit()
    db.refresh(fb)
    return format_feedback_response(fb)

@router.post("/{feedback_id}/notes", response_model=InternalNoteOut)
def add_internal_note(
    feedback_id: int,
    note_in: InternalNoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")

    note = InternalNote(
        feedback_id=fb.id,
        author_id=current_user.id,
        content=note_in.content,
        is_private=note_in.is_private
    )
    db.add(note)
    db.commit()
    db.refresh(note)

    return {
        "id": note.id,
        "content": note.content,
        "is_private": note.is_private,
        "created_at": note.created_at,
        "author_name": current_user.full_name
    }

@router.delete("/{feedback_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_feedback(
    feedback_id: int,
    current_user: User = Depends(require_role(["Admin"])),
    db: Session = Depends(get_db)
):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")

    db.delete(fb)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
