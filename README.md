# ModGuard AI

Hybrid AI-powered YouTube Comment Moderation System.

## Overview

ModGuard AI fetches public YouTube comments from a configured channel (`@sundaskhalid`), identifies spam and toxic comments using a three-tier hybrid pipeline (Rules Engine → TF-IDF + Logistic Regression ML Model → Groq LLM via LangGraph), and presents moderation recommendations through a React dashboard.

All moderation decisions are recommendations for human review—ModGuard AI never automatically deletes, hides, or bans comments.

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, Scikit-learn, LangChain, LangGraph
- **Frontend:** React, Vite, Tailwind CSS, Recharts
- **Database:** Neon PostgreSQL
- **LLM:** Groq

## Local Development

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
