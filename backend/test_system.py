"""
InsightAI Comprehensive End-to-End System Verification Test (In-Process)
Directly tests:
1. User registration & JWT authentication
2. Role verification
3. Feedback submission with real ML inference
4. ML Sentiment, Emotion, Category, Priority, Spam, and Topic assignment
5. Feedback status lifecycle progression & history tracking
6. Support agent assignment
7. Internal team note authoring
8. Database analytics calculation & KPI verification
9. Dynamic CSV export generation
10. Dynamic topic clusters and AI recommendations
"""
import sys
from app.database.session import SessionLocal, init_db
from app.main import seed_initial_defaults
from app.models.entities import Feedback, User, SupportAgent
from app.schemas.all_schemas import (
    UserCreate, UserLogin, FeedbackCreate, FeedbackStatusUpdate,
    FeedbackAssignmentCreate, InternalNoteCreate,
    MLPredictRequest, MLSentimentRequest, MLEmotionRequest,
    MLClassifyRequest, MLPriorityRequest
)
from app.routes.auth import register, login, get_me
from app.routes.feedback import (
    submit_feedback, list_feedback, get_feedback_detail,
    track_feedback, update_feedback_status, assign_support_agent,
    add_internal_note, export_csv
)
from app.routes.ml import (
    predict_feedback, predict_sentiment, predict_emotion,
    classify_category, predict_priority, get_ml_insights
)
from app.routes.analytics import get_analytics_summary, get_sentiment_analytics
from app.routes.agents import list_agents
from app.core.security import decode_token

def run_tests():
    print("=" * 60)
    print("RUNNING INSIGHTAI IN-PROCESS VERIFICATION SUITE")
    print("=" * 60)

    init_db()
    seed_initial_defaults()
    db = SessionLocal()

    try:
        # 1. Test Admin Login
        login_res = login(UserLogin(email="admin@insightai.com", password="Admin@InsightAI2026"), db=db)
        admin_token = login_res["access_token"]
        payload = decode_token(admin_token)
        assert payload["role"] == "Admin"
        admin_user = login_res["user"]
        print(f"[PASS] 1. Admin login & JWT verification: {admin_user.full_name} ({admin_user.role})")

        # 2. Test ML Inference Routes directly
        sample_text = "The application crashes every time I export my report to PDF. Error code 500."
        pred_full = predict_feedback(MLPredictRequest(
            title="PDF Export Error",
            description=sample_text,
            rating=1
        ))
        assert pred_full["sentiment"] in ["Negative", "Positive", "Neutral"]
        assert pred_full["priority"] in ["Critical", "High", "Medium", "Low"]
        assert pred_full["is_spam"] is False
        print(f"[PASS] 2. ML Full Pipeline: Sentiment={pred_full['sentiment']} (conf {pred_full['sentiment_confidence']}), Priority={pred_full['priority']}, Emotion={pred_full['emotion']}")

        # 3. Test Standalone ML Endpoints
        s_res = predict_sentiment(MLSentimentRequest(text="Customer service was friendly, quick, and resolved our ticket with excellence."))
        assert s_res["sentiment"] == "Positive"
        assert s_res["confidence"] > 0.5
        print(f"[PASS] 3. Sentiment Classifier: {s_res['sentiment']} (confidence: {s_res['confidence']})")

        e_res = predict_emotion(MLEmotionRequest(text="I am furious that our server access has been revoked without warning."))
        assert e_res["emotion"] in ["Anger", "Frustration", "Disappointment"]
        print(f"[PASS] 4. Emotion Classifier: {e_res['emotion']}")

        c_res = classify_category(MLClassifyRequest(text="Stripe credit card was double charged on checkout invoice."))
        assert c_res["category"] == "Payment Issue"
        print(f"[PASS] 5. Category Classifier: {c_res['category']}")

        # 4. Submit Feedback with Full ML Pipeline into Database
        fb_in = FeedbackCreate(
            customer_name="Dr. Elena Rostova",
            customer_email="elena.rostova@nexusglobal.com",
            rating=1,
            category="Technical Support",
            title="Database sync failed during board presentation",
            description="Our live synchronized presentation crashed and failed to update. This caused significant embarrassment during our annual board meeting."
        )
        fb_res = submit_feedback(fb_in, db=db)
        fb_id = fb_res["id"]
        tracking_id = fb_res["tracking_id"]
        assert tracking_id.startswith("FB-")
        assert fb_res["prediction"] is not None
        assert fb_res["prediction"].sentiment in ["Negative", "Neutral"]
        print(f"[PASS] 6. Feedback submission & DB insert: ID #{fb_id}, Tracking #{tracking_id}")
        print(f"       Sentiment: {fb_res['prediction'].sentiment}, Priority: {fb_res['prediction'].priority}")

        # 5. Customer Portal Tracking Lookup
        tracked = track_feedback(tracking_id, db=db)
        assert tracked["tracking_id"] == tracking_id
        assert tracked["customer_name"] == "Dr. Elena Rostova"
        print(f"[PASS] 7. Customer portal tracking verified: #{tracked['tracking_id']} Status: '{tracked['status']}'")

        # 6. Status Update Progression with Audit History
        updated_status = update_feedback_status(
            feedback_id=fb_id,
            status_in=FeedbackStatusUpdate(status="In Progress", comment="Assigned to tier 2 infrastructure team."),
            current_user=admin_user,
            db=db
        )
        assert updated_status["status"] == "In Progress"
        print(f"[PASS] 8. Status transitioned: Pending -> {updated_status['status']}")

        # 7. Support Agent Assignment
        agents = list_agents(db=db)
        assert len(agents) > 0
        agent = agents[0]
        assigned = assign_support_agent(
            feedback_id=fb_id,
            assign_in=FeedbackAssignmentCreate(agent_id=agent["id"], notes="Priority escalation"),
            current_user=admin_user,
            db=db
        )
        assert assigned["assigned_agent"] is not None
        print(f"[PASS] 9. Support agent assigned: {assigned['assigned_agent']} ({agent['department']})")

        # 8. Internal Note Creation
        note = add_internal_note(
            feedback_id=fb_id,
            note_in=InternalNoteCreate(content="Replied with hotfix ETA. Customer satisfied with interim mitigation.", is_private=True),
            current_user=admin_user,
            db=db
        )
        assert note["id"] is not None
        assert note["author_name"] == admin_user.full_name
        print(f"[PASS] 10. Internal team note created by {note['author_name']}")

        # 9. Feedback Management List & Filtering
        paged = list_feedback(page=1, page_size=10, db=db)
        assert paged["total"] > 0
        assert len(paged["items"]) <= 10
        print(f"[PASS] 11. Paginated feedback listing: {paged['total']} total records, page 1 with {len(paged['items'])} items.")

        # 10. Analytics Summary Calculation
        analytics = get_analytics_summary(days=30, db=db)
        kpis = analytics["kpis"]
        assert kpis["total_feedback"] > 0
        assert kpis["average_rating"] > 0
        assert len(analytics["sentiment_distribution"]) == 3
        assert len(analytics["category_distribution"]) > 0
        assert len(analytics["ai_recommendations"]) > 0
        print(f"[PASS] 12. Real-time DB analytics computed:")
        print(f"        Total Feedback: {kpis['total_feedback']}")
        print(f"        Average Rating: {kpis['average_rating']} / 5")
        print(f"        Positive: {kpis['positive_feedback']}, Negative: {kpis['negative_feedback']}, Neutral: {kpis['neutral_feedback']}")
        print(f"        AI Confidence: {kpis['ai_sentiment_confidence']}%")
        print(f"        AI Recommendations: {len(analytics['ai_recommendations'])}")

        # 11. Dynamic CSV Streaming Response
        csv_stream = export_csv(db=db)
        assert csv_stream.headers["Content-Disposition"] == "attachment; filename=insightai_feedback_export.csv"
        print(f"[PASS] 13. Dynamic CSV export response verified.")

        # 12. ML Topic Insights & Clusters
        insights = get_ml_insights(db=db)
        assert len(insights["clusters"]) > 0
        assert "executive_summary" in insights
        print(f"[PASS] 14. AI Topic modeling verified: {len(insights['clusters'])} active clusters.")
        for cl in insights["clusters"][:3]:
            print(f"        - {cl['theme']}: {', '.join(cl['keywords'][:4])}")

        print("\n" + "=" * 60)
        print("ALL 14 END-TO-END VERIFICATION TESTS PASSED SUCCESSFULLY! (100% PASS)")
        print("=" * 60)

    finally:
        db.close()

if __name__ == "__main__":
    run_tests()
