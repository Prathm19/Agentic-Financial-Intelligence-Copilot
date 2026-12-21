import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import text

from src.database.connection import engine, SessionLocal
from src.database.models import Company
from src.graph.workflow import ask_financial_copilot
from src.analytics.database_analytics import get_company_financials
from src.analytics.financial_calculator import calculate_kpis


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="Agentic Financial Intelligence Copilot",
    description="AI-powered financial research and analytics API",
    version="1.0.0",
)

from src.agents.rag_agent import close_rag_pipeline


@app.on_event("shutdown")
def shutdown_rag_pipeline():
    close_rag_pipeline()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# PYDANTIC MODELS
# --------------------------------------------------

class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)


class ChatResponse(BaseModel):
    status: str
    question: str
    answer: str
    ticker: str | None = None
    agents_executed: list[str] = Field(default_factory=list)


# --------------------------------------------------
# ROOT
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Financial Intelligence Copilot API",
        "status": "running",
    }


# --------------------------------------------------
# HEALTH
# --------------------------------------------------

@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except Exception:
        logger.exception("Health check failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        )


# --------------------------------------------------
# AI CHAT
# --------------------------------------------------

@app.post("/api/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = ask_financial_copilot(request.question)

        return ChatResponse(
            status=result.get("status", "unknown"),
            question=result.get("question", request.question),
            answer=result.get("answer", "No answer generated."),
            ticker=result.get("ticker"),
            agents_executed=result.get("agents_executed", []),
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception:
        logger.exception("Financial copilot workflow failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the financial query.",
        )


# --------------------------------------------------
# COMPANIES
# --------------------------------------------------

@app.get("/companies")
def get_companies():
    db = SessionLocal()

    try:
        companies = (
            db.query(Company)
            .order_by(Company.ticker)
            .all()
        )

        return [
            {
                "id": company.id,
                "ticker": company.ticker,
                "company_name": company.company_name,
                "sector": company.sector,
            }
            for company in companies
        ]

    except Exception:
        logger.exception("Company retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve companies.",
        )

    finally:
        db.close()


# --------------------------------------------------
# AVAILABLE FINANCIAL YEARS
# --------------------------------------------------

@app.get("/api/v1/analytics/{ticker}/years")
def get_available_financial_years(ticker: str):

    query = text("""
        SELECT DISTINCT fp.financial_year
        FROM financial_periods fp
        JOIN companies c
            ON c.id = fp.company_id
        JOIN financial_values fv
            ON fv.period_id = fp.id
        WHERE UPPER(c.ticker) = :ticker
          AND fp.reporting_scope = 'consolidated'
        ORDER BY fp.financial_year DESC
    """)

    try:
        with engine.connect() as connection:
            rows = connection.execute(
                query,
                {"ticker": ticker.upper()},
            ).fetchall()

        return {
            "ticker": ticker.upper(),
            "financial_years": [
                row.financial_year for row in rows
            ],
        }

    except Exception:
        logger.exception("Financial year retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve financial years.",
        )


# --------------------------------------------------
# COMPANY FINANCIAL ANALYTICS
# --------------------------------------------------

@app.get("/api/v1/analytics/{ticker}/{financial_year}")
def get_company_analytics(
    ticker: str,
    financial_year: str,
):

    ticker = ticker.upper()

    try:
        financials = get_company_financials(
            ticker,
            financial_year,
        )

        if not financials:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"No consolidated financial data found "
                    f"for {ticker} {financial_year}."
                ),
            )

        kpis = calculate_kpis(financials)

        chart_metrics = [
            "revenue_from_operations",
            "profit_for_the_year",
            "total_assets",
            "total_equity",
            "net_cash_from_operating_activities",
        ]

        chart_data = {
            metric: financials.get(metric)
            for metric in chart_metrics
            if financials.get(metric) is not None
        }

        return {
            "status": "success",
            "ticker": ticker,
            "financial_year": financial_year,
            "reporting_scope": "consolidated",
            "kpis": kpis,
            "financials": chart_data,
            "available_metrics": len(financials),
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )

    except Exception:
        logger.exception(
            "Analytics retrieval failed for %s %s",
            ticker,
            financial_year,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to calculate company analytics.",
        )
