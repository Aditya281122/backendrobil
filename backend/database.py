"""
🗄️ DATABASE CONFIGURATION

This file sets up the database where your app data is stored.
It creates a SQLite database file called 'pos_backend.db'.

WHAT IT DOES:
- Creates database connection
- Sets up database sessions
- Handles database operations

DATABASE FILE:
- pos_backend.db (auto-created)
- Contains all your app data (sales, inventory, accounts, etc.)

DON'T TOUCH THIS FILE - It's automatically configured.
"""
import os
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./pos_backend.db")

# For SQLite in development, use StaticPool to handle threading issues
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
