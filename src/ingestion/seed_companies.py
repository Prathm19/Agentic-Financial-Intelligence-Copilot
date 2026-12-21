from sqlalchemy.orm import Session

from src.database.connection import (
    Base,
    engine,
    SessionLocal
)

from src.database.models import Company


COMPANIES = [
    {
        "ticker": "TCS",
        "company_name": "Tata Consultancy Services",
        "sector": "Information Technology"
    },
    {
        "ticker": "INFY",
        "company_name": "Infosys Limited",
        "sector": "Information Technology"
    },
    {
        "ticker": "WIPRO",
        "company_name": "Wipro Limited",
        "sector": "Information Technology"
    },
    {
        "ticker": "RELIANCE",
        "company_name": "Reliance Industries Limited",
        "sector": "Energy"
    },
    {
        "ticker": "HDFCBANK",
        "company_name": "HDFC Bank Limited",
        "sector": "Banking"
    }
]


def seed_companies():

    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    try:

        inserted = 0

        for item in COMPANIES:

            existing = (
                db.query(Company)
                .filter_by(ticker=item["ticker"])
                .first()
            )

            if existing is None:

                db.add(Company(**item))
                inserted += 1

        db.commit()

        print(f"Successfully inserted {inserted} companies.")

        print(
            f"Total companies: {db.query(Company).count()}"
        )

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":
    seed_companies()
