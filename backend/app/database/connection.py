"""
Database connection and session management.
Provides SQLAlchemy engine, session factory, and FastAPI dependencies.
"""
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from app.core.config import get_settings
from app.database.models import Base


# Get settings
settings = get_settings()

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Test connections before using them
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def init_db():
    """
    Initialize the database by creating all tables if they don't exist.
    This is called on application startup.
    """
    # Check if tables already exist
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    # Create only missing tables
    if not existing_tables:
        # If no tables exist, create all
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully")
    else:
        # Check for specific tables
        required_tables = {"users", "products", "stock_logs"}
        missing_tables = required_tables - set(existing_tables)
        
        if missing_tables:
            print(f"⚠ Warning: Missing tables: {missing_tables}")
            print("Consider running: mysql> SOURCE database/schema.sql")
        else:
            print("✓ All required tables exist in database")


def get_db() -> Session:
    """
    FastAPI dependency that provides a database session.
    Usage: db: Session = Depends(get_db)
    
    Yields:
        SQLAlchemy Session for database operations
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
