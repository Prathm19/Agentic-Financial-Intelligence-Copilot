from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from sqlalchemy import text

from src.database.connection import (
    engine,
    Base,
    get_db,
    settings
)

from src.database.models import Company


app = FastAPI(
    title=settings.APP_NAME,
    description="Agentic Financial Intelligence and Analytics Copilot",
    version="1.0.0"
)


# React frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():

    return {
        "message": "Financial Intelligence Copilot API",
        "status": "running"
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.get("/companies")
def get_companies(db: Session = Depends(get_db)):

    companies = db.query(Company).order_by(
        Company.ticker
    ).all()

    return [
        {
            "id": company.id,
            "ticker": company.ticker,
            "company_name": company.company_name,
            "sector": company.sector
        }
        for company in companies
    ]
