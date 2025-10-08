"""
Figures API endpoints.
"""

from fastapi import APIRouter, HTTPException
import os
import psycopg2
from typing import List
from dotenv import load_dotenv

from ..models.schemas import Figure

load_dotenv()

router = APIRouter()

# Database configuration
DB_NAME = os.getenv("POSTGRES_DB", "learn_from_the_best")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")


def get_db_connection():
    """Get database connection."""
    conn_params = {
        "dbname": DB_NAME,
        "user": DB_USER,
        "host": DB_HOST,
        "port": DB_PORT
    }
    if DB_PASSWORD:
        conn_params["password"] = DB_PASSWORD
    return psycopg2.connect(**conn_params)


@router.get("/figures", response_model=List[Figure])
def get_figures():
    """Get all available figures."""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, slug, name, birth_date, death_date, era, bio
            FROM figures
            ORDER BY id
        """)

        figures = []
        for row in cursor.fetchall():
            figures.append(Figure(
                id=row[0],
                slug=row[1],
                name=row[2],
                birth_date=str(row[3]) if row[3] else None,
                death_date=str(row[4]) if row[4] else None,
                era=row[5],
                bio=row[6]
            ))

        return figures

    finally:
        cursor.close()
        conn.close()


@router.get("/figures/{slug}", response_model=Figure)
def get_figure(slug: str):
    """Get a specific figure by slug."""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, slug, name, birth_date, death_date, era, bio
            FROM figures
            WHERE slug = %s
        """, (slug,))

        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Figure '{slug}' not found")

        return Figure(
            id=row[0],
            slug=row[1],
            name=row[2],
            birth_date=str(row[3]) if row[3] else None,
            death_date=str(row[4]) if row[4] else None,
            era=row[5],
            bio=row[6]
        )

    finally:
        cursor.close()
        conn.close()
