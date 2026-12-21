from pathlib import Path

from sqlalchemy import text

from src.database.connection import engine


def initialize_database():

    schema_path = (
        Path(__file__).parent / "schema_phase3.sql"
    )

    schema = schema_path.read_text(encoding="utf-8")

    with engine.begin() as connection:

        connection.execute(text(schema))

    print("\nPHASE 3 DATABASE INITIALIZED")

    with engine.connect() as connection:

        tables = connection.execute(
            text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name
            """)
        ).fetchall()

        print("\nAvailable tables:")

        for table in tables:
            print("-", table[0])


if __name__ == "__main__":
    initialize_database()
