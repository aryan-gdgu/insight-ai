"""
InsightAI Backend Application Entrypoint
FastAPI application with REST APIs, CORS, ML inference, and DB lifecycle.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.database.session import init_db, SessionLocal
from app.models.entities import User, Category, SupportAgent
from app.core.security import get_password_hash
from app.routes import auth, feedback, ml, analytics, agents
from app.ml.inference import ml_engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("insightai")

def seed_initial_defaults():
    """Seeds default categories, admin user, and support agents if database is fresh."""
    db = SessionLocal()
    try:
        # Default Categories
        default_categories = [
            ("General", "General questions and general company observations"),
            ("Product", "Product functionality, speed, and usability feedback"),
            ("Technical Support", "Bug reports, error codes, and technical issues"),
            ("Delivery", "Physical hardware deliveries and parcel shipment inquiries"),
            ("Billing", "Invoices, payment charges, and subscription management"),
            ("Customer Service", "Support team interactions and agent communication"),
            ("Suggestions", "Ideas for future capabilities and enhancements"),
            ("Complaints", "Escalated grievances and customer service friction")
        ]
        for name, desc in default_categories:
            if not db.query(Category).filter(Category.name == name).first():
                db.add(Category(name=name, description=desc))

        # Default Admin User
        admin_email = "admin@insightai.com"
        admin_user = db.query(User).filter(User.email == admin_email).first()
        if not admin_user:
            admin_user = User(
                email=admin_email,
                hashed_password=get_password_hash("Admin@InsightAI2026"),
                full_name="InsightAI Administrator",
                role="Admin",
                is_active=True
            )
            db.add(admin_user)
            db.flush()

        # Default Support Agents
        agent_email_1 = "sarah.support@insightai.com"
        if not db.query(User).filter(User.email == agent_email_1).first():
            agent1 = User(
                email=agent_email_1,
                hashed_password=get_password_hash("Support@Agent2026"),
                full_name="Sarah Jenkins",
                role="Support Agent",
                is_active=True
            )
            db.add(agent1)
            db.flush()
            db.add(SupportAgent(user_id=agent1.id, department="Technical Support", tier="Tier 2", is_available=True, active_ticket_count=0))

        agent_email_2 = "david.agent@insightai.com"
        if not db.query(User).filter(User.email == agent_email_2).first():
            agent2 = User(
                email=agent_email_2,
                hashed_password=get_password_hash("Support@Agent2026"),
                full_name="David Miller",
                role="Support Agent",
                is_active=True
            )
            db.add(agent2)
            db.flush()
            db.add(SupportAgent(user_id=agent2.id, department="Billing & Escalations", tier="Escalation", is_available=True, active_ticket_count=0))

        # Default Customer User
        cust_email = "demo.customer@insightai.com"
        if not db.query(User).filter(User.email == cust_email).first():
            cust = User(
                email=cust_email,
                hashed_password=get_password_hash("Customer@InsightAI2026"),
                full_name="Alex Johnson",
                role="Customer",
                is_active=True
            )
            db.add(cust)

        db.commit()
        logger.info("Default seed categories and default demo users ensured.")
    except Exception as e:
        logger.error(f"Error seeding default database records: {e}")
        db.rollback()
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing InsightAI Database...")
    init_db()
    seed_initial_defaults()
    logger.info("Initializing ML Models...")
    _ = ml_engine
    yield
    # Shutdown
    logger.info("Shutting down InsightAI...")

app = FastAPI(
    title="InsightAI - Advanced AI-Powered Feedback Management System",
    description="Production-grade AI Feedback Management API with real-time sentiment analysis, emotion detection, category classification, priority prediction, spam detection, topic modeling, and analytics.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local dev flexibility
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(feedback.router, prefix=settings.API_V1_STR)
app.include_router(ml.router, prefix=settings.API_V1_STR)
app.include_router(analytics.router, prefix=settings.API_V1_STR)
app.include_router(agents.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "service": "InsightAI API",
        "status": "online",
        "version": "1.0.0",
        "docs_url": "/docs",
        "endpoints": {
            "auth": f"{settings.API_V1_STR}/auth",
            "feedback": f"{settings.API_V1_STR}/feedback",
            "ml": f"{settings.API_V1_STR}/ml",
            "analytics": f"{settings.API_V1_STR}/analytics",
            "agents": f"{settings.API_V1_STR}/agents"
        }
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "ml_loaded": ml_engine.sentiment_model is not None,
        "database": "connected"
    }
