"""
InsightAI Database Seeder
Seeds realistic enterprise customer feedback records across the last 30 days,
executes real ML inference for predictions, assigns support agents, adds team notes,
and creates realistic status lifecycles.
"""
import os
import random
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.database.session import SessionLocal, init_db
from app.models.entities import (
    Feedback, FeedbackPrediction, FeedbackAssignment,
    InternalNote, FeedbackStatusHistory, SupportAgent, User
)
from app.ml.inference import ml_engine

def seed_database(num_records: int = 55):
    init_db()
    db = SessionLocal()
    try:
        # Check if already seeded
        existing_count = db.query(Feedback).count()
        if existing_count >= 20:
            print(f"Database already has {existing_count} feedback records. Skipping bulk seed.")
            return

        from app.main import seed_initial_defaults
        seed_initial_defaults()

        agents = db.query(SupportAgent).all()
        admin = db.query(User).filter(User.role == "Admin").first()

        # Load training dataset samples
        csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "ml", "datasets", "feedback_training_data.csv"))
        if not os.path.exists(csv_path):
            from ml.training.dataset_generator import generate_dataset
            df = generate_dataset(200)
        else:
            import pandas as pd
            df = pd.read_csv(csv_path)

        clean_samples = df[df["is_spam"] == False].sample(n=min(num_records, len(df)), random_state=42).to_dict(orient="records")

        statuses = ["Pending", "Under Review", "In Progress", "Resolved", "Closed"]
        status_weights = [0.25, 0.20, 0.25, 0.20, 0.10]

        now = datetime.now(timezone.utc)
        print(f"Seeding {len(clean_samples)} feedback records with real ML inference...")

        for idx, row in enumerate(clean_samples):
            # Spread across last 28 days
            days_ago = random.randint(0, 28)
            hours_ago = random.randint(0, 23)
            created_dt = now - timedelta(days=days_ago, hours=hours_ago)

            status = random.choices(statuses, weights=status_weights)[0]

            # Run actual ML inference
            ml_res = ml_engine.predict_full_pipeline(
                title=row["title"],
                description=row["description"],
                rating=int(row["rating"])
            )

            fb = Feedback(
                customer_name=row["customer_name"],
                customer_email=row["customer_email"],
                rating=int(row["rating"]),
                category=row["category"],
                title=row["title"],
                description=row["description"],
                status=status,
                created_at=created_dt,
                updated_at=created_dt + timedelta(hours=random.randint(1, 12))
            )
            db.add(fb)
            db.flush()

            # Prediction
            pred = FeedbackPrediction(
                feedback_id=fb.id,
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
                model_version=ml_res["model_version"],
                created_at=created_dt
            )
            db.add(pred)

            # Status history
            h1 = FeedbackStatusHistory(
                feedback_id=fb.id,
                old_status=None,
                new_status="Pending",
                comment="Received and processed by InsightAI NLP pipeline.",
                created_at=created_dt
            )
            db.add(h1)

            if status != "Pending":
                h2 = FeedbackStatusHistory(
                    feedback_id=fb.id,
                    old_status="Pending",
                    new_status=status,
                    comment=f"Status advanced to {status}.",
                    created_at=created_dt + timedelta(hours=2)
                )
                db.add(h2)

            # Assign agent if In Progress or Resolved
            if status in ["In Progress", "Resolved", "Closed"] and agents:
                assigned_agent = random.choice(agents)
                assign = FeedbackAssignment(
                    feedback_id=fb.id,
                    agent_id=assigned_agent.id,
                    assigned_by=admin.id if admin else None,
                    assigned_at=created_dt + timedelta(hours=1),
                    status=status,
                    notes=f"Auto-routed to {assigned_agent.department} based on predicted category '{ml_res['predicted_category']}'."
                )
                db.add(assign)
                assigned_agent.active_ticket_count += 1

                # Internal note
                note_text = random.choice([
                    "Investigating logs for this session. Root cause looks related to recent gateway deployment.",
                    "Reached out to customer via support portal with troubleshooting instructions.",
                    "Verified fix on staging environment; deploying patch in tonight's maintenance window.",
                    "Customer confirmed resolution. Ticket can be closed after 24h follow up."
                ])
                note = InternalNote(
                    feedback_id=fb.id,
                    author_id=assigned_agent.user_id,
                    content=note_text,
                    is_private=True,
                    created_at=created_dt + timedelta(hours=3)
                )
                db.add(note)

        db.commit()
        print(f"Successfully seeded database with {len(clean_samples)} feedback records.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database(60)
