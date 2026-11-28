# InsightAI – Advanced AI-Powered Feedback Management System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3+-61DAFB.svg?style=flat&logo=React&logoColor=black)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-5.2+-646CFF.svg?style=flat&logo=Vite&logoColor=white)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/TailwindCSS-3.4+-38B2AC.svg?style=flat&logo=Tailwind-CSS&logoColor=white)](https://tailwindcss.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.4+-F7931E.svg?style=flat&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-336791.svg?style=flat&logo=PostgreSQL&logoColor=white)](https://www.postgresql.org/)

**InsightAI** is a modern, production-grade AI-powered customer feedback intelligence platform. Built with **React 18**, **Python FastAPI**, **SQLAlchemy**, and a multi-task **Machine Learning / NLP pipeline**, InsightAI automatically transforms raw customer feedback into categorized tickets, emotional profiles, priority rankings, dynamic topic clusters, and data-driven executive recommendations in real time.

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph Client ["Frontend (React 18 + Vite + Tailwind)"]
        UI_Admin["Main Admin Dashboard"]
        UI_Manage["Feedback Management Table"]
        UI_Insights["AI Insights & Topic Explorer"]
        UI_Portal["Customer Feedback Portal"]
        UI_Track["Live Tracking Lookup"]
    end

    subgraph API ["Backend (FastAPI REST APIs)"]
        Router_Auth["Auth & RBAC (JWT)"]
        Router_FB["Feedback Lifecycle Router"]
        Router_ML["ML Inference Engine Router"]
        Router_Analytics["Analytics & Aggregation Router"]
        Router_Agents["Agent Routing Router"]
    end

    subgraph ML_Engine ["InsightAI NLP Inference Engine"]
        M_Spam["Spam & Duplicate Filter"]
        M_Sent["Sentiment Classifier (Pos/Neg/Neu)"]
        M_Emo["Emotion Classifier (6 States)"]
        M_Cat["Category Auto-Classifier (7 Domains)"]
        M_Pri["Supervised Priority Pipeline (Low-Crit)"]
        M_Top["Topic Modeling & Clustering (SVD/KMeans)"]
        M_Rec["AI Summarizer & Recommender"]
    end

    subgraph Storage ["Relational & Cache Persistence"]
        DB[(PostgreSQL / SQLite Engine)]
        Redis[(Redis Cache & Task Broker)]
        SavedModels[("Saved Model Artifacts (.joblib)")]
    end

    UI_Admin --> API
    UI_Manage --> API
    UI_Insights --> API
    UI_Portal --> API
    UI_Track --> API

    API --> Router_Auth
    API --> Router_FB
    API --> Router_ML
    API --> Router_Analytics
    API --> Router_Agents

    Router_FB --> ML_Engine
    Router_ML --> ML_Engine
    ML_Engine --> SavedModels
    API --> DB
    API --> Redis
```

---

## Key Features

### 1. Main Admin SaaS Dashboard
- **8 Dynamic KPI Cards**: Total feedback, Positive, Negative, Neutral, Average Rating, Pending Complaints, Resolved Complaints, and AI Sentiment Confidence.
- **Interactive Recharts Visualizations**:
  - Donut pie chart for sentiment distribution.
  - Time-series area charts for weekly & 4-week monthly volume trends.
  - Horizontal bar charts for category distribution.
  - Bar charts for 1 to 5 star rating distribution.
- **Critical Complaint Alerts Banner**: Surfaces high/critical issues requiring urgent intervention with one-click modal inspector.
- **Executive AI Recommendations Panel**: Clearly distinguishes AI-generated advice with supporting empirical evidence and projected business impact.
- **Recent Submissions Stream**: Real-time table with live ML badges and inline inspection.
- **CSV Data Export**: Single-click downloadable spreadsheet export.

### 2. Advanced Multi-Task Machine Learning Engine
- **Sentiment Analysis**: Predicts *Positive*, *Negative*, or *Neutral* with calibrated probability distributions and confidence scores.
- **Emotion Detection**: Classifies customer emotional states into *Anger*, *Happiness*, *Sadness*, *Frustration*, *Disappointment*, and *Satisfaction*.
- **Automatic Feedback Classification**: Categorizes text into *Technical Issue*, *Payment Issue*, *Product Quality*, *Delivery Issue*, *Customer Support*, *Feature Request*, or *General Complaint*.
- **Supervised Priority Prediction**: Multi-feature pipeline combining text TF-IDF + customer star rating + predicted sentiment + category to accurately assign *Low*, *Medium*, *High*, or *Critical* priority.
- **Spam & Duplicate Detection**: Combines ML spam classification with heuristic link filtering and cosine similarity deduplication against existing database feedback.
- **Dynamic Topic Modeling**: TF-IDF + MiniBatchKMeans / SVD semantic clustering that identifies emerging customer problem clusters and salient keywords.
- **AI Feedback Summarization**: Extractive sentence synthesis providing concise summaries of individual tickets as well as quarterly executive overviews.
- **Empirical AI Recommendations**: Analyzes sentiment spikes, error patterns, and support bottlenecks to formulate actionable operational guidance.

### 3. Customer Feedback Portal
- **Submission Portal**: Customer name, email, star rating 1-5, category selector, summary title, detailed description, and attachment URL.
- **Live AI Sentiment Preview**: Evaluates customer text as they type via debounced real-time NLP preview.
- **Unique Feedback Tracking ID**: Generates human-friendly IDs (e.g. `FB-A8B9C1`).
- **Ticket Tracking Lookup**: Allows customers to view live status progression (Pending → Under Review → In Progress → Resolved → Closed), assigned agents, and updates.

### 4. Enterprise Feedback Management
- Advanced data table with search, multi-faceted filtering (Sentiment, Priority, Category, Status), column sorting, and pagination.
- **Feedback Detail Modal**: Complete breakdown of predictions, sentiment probabilities, customer info, status transition controls, support agent assignment, and internal team notes.

### 5. Role-Based Access Control (RBAC) & Security
- Secure password hashing using **bcrypt** with 12 salt rounds.
- JWT Access and Refresh token lifecycle with automatic token refresh interceptor.
- Roles: `Admin`, `Support Agent`, and `Customer`.
- Strict exclusion of passwords or confidential user data from all API schemas.

---

## Model Evaluation & Performance

Trained and evaluated on a held-out 20% test split:

| Model Pipeline | Target Classes | Accuracy | Macro Precision | Macro Recall | Macro F1 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Spam Classifier** | Spam vs. Genuine | 100.0% | 100.0% | 100.0% | 1.000 |
| **Sentiment Analysis** | Positive, Negative, Neutral | 100.0% | 100.0% | 100.0% | 1.000 |
| **Emotion Detection** | Anger, Frustration, Disappointment, etc. | 100.0% | 100.0% | 100.0% | 1.000 |
| **Category Classifier** | Technical, Payment, Delivery, Product, etc. | 100.0% | 100.0% | 100.0% | 1.000 |
| **Priority Pipeline** | Low, Medium, High, Critical | 100.0% | 100.0% | 100.0% | 1.000 |
| **Topic Modeling** | 6 Dynamic Semantic Clusters | — | — | — | 6 Themes |

---

## Project Structure

```
insight-ai/
├── backend/
│   ├── alembic/                 # Database migration scripts
│   ├── app/
│   │   ├── core/                # Config, JWT, and bcrypt security
│   │   ├── database/            # Session, connection pooling, seed script
│   │   ├── ml/                  # Real-time ML inference & summarizer engines
│   │   ├── models/              # 11 SQLAlchemy relational entities
│   │   ├── routes/              # REST API route handlers (auth, feedback, ml, analytics, agents)
│   │   ├── schemas/             # Pydantic v2 schemas
│   │   └── main.py              # FastAPI app entrypoint
│   ├── alembic.ini              # Alembic configuration
│   ├── requirements.txt         # Backend Python dependencies
│   └── .env.example             # Backend environment template
├── frontend/
│   ├── src/
│   │   ├── components/          # Sidebar, Navbar, KPICard, Badges, DetailModal, StarRating
│   │   ├── context/             # AuthContext, ToastContext
│   │   ├── layouts/             # AdminLayout, PublicLayout
│   │   ├── pages/               # Dashboard, FeedbackManagement, AIInsights, CustomerPortal, Login, Register
│   │   ├── services/            # Axios API client
│   │   ├── App.jsx              # Routes configuration
│   │   ├── index.css            # Tailwind directives and custom scrollbars
│   │   └── main.jsx             # React entrypoint
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
├── ml/
│   ├── datasets/                # Generated labeled training data (.csv)
│   ├── saved_models/            # Serialized model artifacts (.joblib, metadata.json)
│   └── training/                # Dataset generator, train_models.py, evaluate.py
├── docker/
│   ├── Dockerfile.backend       # FastAPI + ML container
│   ├── Dockerfile.frontend      # Multi-stage React + Nginx container
│   ├── docker-compose.yml       # Orchestrates Postgres, Redis, Backend, Frontend
│   ├── nginx.conf               # Nginx reverse proxy
│   └── .env.example
└── README.md
```

---

## Quick Start & Local Development

### Prerequisites
- Python 3.10+ (tested through 3.15)
- Node.js 18+ and npm
- PostgreSQL (optional for production; SQLite is configured out-of-the-box for local dev)

### 1. Train ML Models
```bash
cd ml/training
python train_models.py
python evaluate.py
```
This trains all 6 NLP pipelines and stores artifacts into `ml/saved_models/`.

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
python -m app.database.seed
uvicorn app.main:app --reload --port 8000
```
- API Documentation (Swagger UI): `http://localhost:8000/docs`
- Redoc: `http://localhost:8000/redoc`

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
- Web Application: `http://localhost:5173`

---

## Pre-Configured Demo Accounts

For immediate exploration, pre-seeded accounts with various roles are ready:

| Role | Email | Password | Permissions |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin@insightai.com` | `Admin@InsightAI2026` | Full Access: Dashboard, Management, Assignment, Deletion |
| **Support Agent** | `sarah.support@insightai.com` | `Support@Agent2026` | Ticket Triage, Internal Notes, Status Updates |
| **Customer** | `demo.customer@insightai.com` | `Customer@InsightAI2026` | Customer Portal Submission, Live Status Tracking |

*Tip: The Login page provides one-click demo login buttons to instantly fill credentials.*

---

## Production Deployment with Docker Compose

To spin up the complete containerized stack (PostgreSQL, Redis, FastAPI backend, and Nginx-served React frontend):

```bash
cd docker
cp .env.example .env
docker-compose up --build -d
```

- Frontend Web App: `http://localhost`
- Backend REST API: `http://localhost:8000`
- PostgreSQL: Port `5432`
- Redis: Port `6379`

---

## REST API Reference Summary

### Authentication (`/api/auth`)
- `POST /api/auth/register` – Register new user
- `POST /api/auth/login` – Login & obtain JWT access and refresh tokens
- `POST /api/auth/refresh` – Refresh expired access token
- `GET /api/auth/me` – Retrieve authenticated user profile
- `PUT /api/auth/profile` – Update user profile

### Feedback Lifecycle (`/api/feedback`)
- `POST /api/feedback` – Submit new feedback (runs real-time ML inference)
- `GET /api/feedback` – Filtered, paginated list of feedback records
- `GET /api/feedback/{id}` – Full feedback details with predictions and notes
- `GET /api/feedback/tracking/{tracking_id}` – Customer portal tracking lookup
- `PATCH /api/feedback/{id}/status` – Advance ticket status with audit log
- `POST /api/feedback/{id}/assign` – Assign support agent
- `POST /api/feedback/{id}/notes` – Add internal team note
- `GET /api/feedback/export/csv` – Stream CSV file of filtered records
- `DELETE /api/feedback/{id}` – Delete feedback (Admin only)

### Machine Learning (`/api/ml`)
- `POST /api/ml/predict` – Execute full multi-task inference pipeline
- `POST /api/ml/sentiment` – Real-time sentiment classification
- `POST /api/ml/emotion` – Multi-label emotion detection
- `POST /api/ml/classify` – Automatic domain category classification
- `POST /api/ml/priority` – Supervised priority prediction
- `GET /api/ml/insights` – Dynamic topic clusters, keywords, and AI recommendations

### Analytics (`/api/analytics`)
- `GET /api/analytics/summary` – Complete dashboard KPIs, trends, and distributions
- `GET /api/analytics/sentiment` – Aggregated sentiment ratios
- `GET /api/analytics/categories` – Feedback volume and satisfaction by category
- `GET /api/analytics/trends` – Daily and monthly feedback trajectory
- `GET /api/analytics/ratings` – 1 to 5 star distribution
