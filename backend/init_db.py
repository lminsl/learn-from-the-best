#!/usr/bin/env python3
"""
Database initialization script.
Creates the database, runs schema creation, and loads sample data.
"""

import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_NAME = os.getenv("POSTGRES_DB", "learn_from_the_best")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")


def create_database():
    """Create the database if it doesn't exist."""
    print(f"Checking if database '{DB_NAME}' exists...")

    try:
        # Connect to postgres database to create our database
        conn_params = {
            "dbname": "postgres",
            "user": DB_USER,
            "host": DB_HOST,
            "port": DB_PORT
        }
        if DB_PASSWORD:
            conn_params["password"] = DB_PASSWORD
        conn = psycopg2.connect(**conn_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_NAME,)
        )

        if cursor.fetchone():
            print(f"✓ Database '{DB_NAME}' already exists")
        else:
            cursor.execute(f"CREATE DATABASE {DB_NAME}")
            print(f"✓ Database '{DB_NAME}' created")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"✗ Error creating database: {e}")
        sys.exit(1)


def run_schema():
    """Run the schema creation script."""
    print("\nRunning schema creation...")

    try:
        conn_params = {
            "dbname": DB_NAME,
            "user": DB_USER,
            "host": DB_HOST,
            "port": DB_PORT
        }
        if DB_PASSWORD:
            conn_params["password"] = DB_PASSWORD
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()

        # Read and execute schema file
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, 'r') as f:
            schema_sql = f.read()

        cursor.execute(schema_sql)
        conn.commit()

        print("✓ Schema created successfully")

        # Verify tables were created
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """)

        tables = cursor.fetchall()
        print(f"\n✓ Created {len(tables)} tables:")
        for table in tables:
            print(f"  - {table[0]}")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"✗ Error running schema: {e}")
        sys.exit(1)


def load_sample_data():
    """Load sample data for figures."""
    print("\nLoading sample data...")

    try:
        conn_params = {
            "dbname": DB_NAME,
            "user": DB_USER,
            "host": DB_HOST,
            "port": DB_PORT
        }
        if DB_PASSWORD:
            conn_params["password"] = DB_PASSWORD
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()

        # Read and execute sample data file
        sample_data_path = os.path.join(os.path.dirname(__file__), "sample_data.sql")
        with open(sample_data_path, 'r') as f:
            sample_sql = f.read()

        cursor.execute(sample_sql)
        conn.commit()

        # Verify data was loaded
        cursor.execute("SELECT COUNT(*) FROM figures")
        figure_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM sources")
        source_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM content")
        content_count = cursor.fetchone()[0]

        print(f"✓ Sample data loaded:")
        print(f"  - {figure_count} figures")
        print(f"  - {source_count} sources")
        print(f"  - {content_count} content chunks")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"✗ Error loading sample data: {e}")
        sys.exit(1)


def main():
    """Main initialization function."""
    print("="*60)
    print("Learn From The Best - Database Initialization")
    print("="*60)

    create_database()
    run_schema()
    load_sample_data()

    print("\n" + "="*60)
    print("✅ Database initialization complete!")
    print("="*60)
    print(f"\nConnection string:")
    print(f"postgresql://{DB_USER}:****@{DB_HOST}:{DB_PORT}/{DB_NAME}")


if __name__ == "__main__":
    main()
