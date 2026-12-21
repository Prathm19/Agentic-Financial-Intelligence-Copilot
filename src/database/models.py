from sqlalchemy import Column, Integer, String
from src.database.connection import Base


class Company(Base):

    __tablename__ = "companies"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    ticker = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    company_name = Column(
        String(150),
        nullable=False
    )

    sector = Column(
        String(100),
        nullable=True
    )
