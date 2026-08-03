"""
Database runtime infrastructure layer.

Purpose:
- Create database engine
- Configure connection pooling
- Create database sessions
- Provide reusable DB access across the application

Architecture:

FastAPI Request
       ↓
    Session
       ↓
 borrows connection
       ↓
     Engine
       ↓
 Connection Pool
       ↓
   PostgreSQL

Used by:
- FastAPI routes
- Services
- Repositories
- Workers

What breaks if removed?
- No database connectivity
- No session creation
- No persistence layer

Quick Recall:
Engine = database infrastructure manager.
Session = unit of work / transaction boundary.
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings


# ---------------------------------------------------------------------------
# Quick Recall:
# DATABASE_URL is the connection string used by SQLAlchemy to reach PostgreSQL.
#
# Format:
# postgresql+asyncpg://user:password@host:port/database
#
# Components:
# postgresql -> database type
# asyncpg    -> async PostgreSQL driver
# user/pass  -> authentication
# host/port  -> database location
# database   -> target database
#
# Given .env:
#
# POSTGRES_HOST=localhost
# POSTGRES_PORT=5432
# POSTGRES_DB=orka
# POSTGRES_USER=orka
# POSTGRES_PASSWORD=orka
#
# DATABASE_URL becomes:
#
# postgresql+asyncpg://orka:orka@localhost:5432/orka
#
# Mental Model:
#
# DATABASE_URL is simply the complete address
# SQLAlchemy uses to reach PostgreSQL.
#
# Similar to:
# https://google.com
#
# but for a database instead of a website.
#
# Why it exists?
# SQLAlchemy needs a single connection string describing how to connect
# to PostgreSQL.
#
# Used by:
# - SQLAlchemy Engine
#
# What breaks if removed?
# - Engine cannot be created
# - Application cannot connect to PostgreSQL
# ---------------------------------------------------------------------------

DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{settings.POSTGRES_USER}:"
    f"{settings.POSTGRES_PASSWORD}@"
    f"{settings.POSTGRES_HOST}:"
    f"{settings.POSTGRES_PORT}/"
    f"{settings.POSTGRES_DB}"
)


# ---------------------------------------------------------------------------
# Quick Recall:
# Engine = application-wide database infrastructure manager.
#
# Responsibilities:
# - create database connections
# - maintain connection pool
# - communicate with PostgreSQL
# - reuse existing connections efficiently
#
# Mental Model:
#
#     Engine
#         ↓
#     Connection Pool
#         ↓
#     PostgreSQL
#
# Why it exists?
# Opening a brand-new database connection for every query is expensive.
#
# The Engine manages a pool of reusable connections and provides a
# centralized way for the application to talk to PostgreSQL.
#
# Used by:
# - Sessions
# - Repositories
# - Services
# - Workers
#
# What breaks if removed?
# - No connection pool
# - No DB communication
# - No session creation
#
# Engine Quick Recall:
#
# Engine owns:
# - connection creation
# - connection pooling
# - database communication
#
# Engine does NOT:
# - track ORM objects
# - manage transactions
#
# Those responsibilities belong to Sessions.
#
# Important:
#
# Engine != Connection
#
# One Engine manages many database connections.
# ---------------------------------------------------------------------------

engine = create_async_engine(
    DATABASE_URL,

    # Show raw SQL queries in logs.
    # Useful for debugging.
    # We'll keep this False and later use structured logging.
    echo=False,

    # pool_pre_ping Quick Recall:
    #
    # Database connections in the pool can become stale if they sit idle
    # and PostgreSQL closes them.
    #
    # Before reusing a connection:
    #
    # Borrow Connection
    #        ↓
    # "Are you alive?"
    #        ↓
    # Yes -> Use it
    # No  -> Replace it
    #
    # Prevents:
    # - connection closed errors
    # - stale connection failures
    # - broken pipe errors
    pool_pre_ping=True,
)


# ---------------------------------------------------------------------------
# Quick Recall:
# SessionLocal is a Session Factory.
#
# It does NOT create a session immediately.
#
# Instead:
#
# SessionLocal()
#
# creates a new Session whenever one is needed.
#
# Mental Model:
#
# Engine
#    ↓
# Session Factory (SessionLocal)
#    ↓
# Session
#
# Runtime Example:
#
# Request A
#    ↓
# SessionLocal()
#    ↓
# Session A
#
# Request B
#    ↓
# SessionLocal()
#    ↓
# Session B
#
# Many Sessions
#        ↓
# One Engine
#
# Why it exists?
#
# We need a standardized way to create database sessions
# across the entire application.
#
# Used by:
# - FastAPI routes
# - Services
# - Repositories
# - Workers
#
# What breaks if removed?
# - No session creation
# - No transaction boundaries
# - No database operations
#
# Session Quick Recall:
#
# Session = Unit of Work
#
# Examples:
#
# Create Job
# Update Job Status
# Insert Execution Log
# Commit
#
# All belong to a single Session.
#
# Important:
#
# Session != Connection
#
# Session borrows a connection from the Engine when needed.
# ---------------------------------------------------------------------------

SessionLocal = async_sessionmaker(
    bind=engine,

    # Session type to create.
    class_=AsyncSession,

    # Prevent ORM objects from becoming invalid
    # immediately after commit().
    #
    # Default behavior:
    #
    # commit()
    #    ↓
    # object expires
    #
    # Accessing attributes may trigger another DB query.
    #
    # Setting False keeps ORM objects usable after commit.
    expire_on_commit=False,
)


# ---------------------------------------------------------------------------
# Quick Recall:
# get_db() is a FastAPI dependency that provides a database Session
# to request handlers and automatically cleans it up afterward.
#
# Why it exists?
#
# Every request needs its own Session.
#
# We do NOT want developers manually creating and closing sessions
# throughout the codebase.
#
# FastAPI dependency injection handles that for us.
#
# Mental Model:
#
# Request Starts
#       ↓
# Create Session
#       ↓
# Use Session
#       ↓
# Request Ends
#       ↓
# Close Session
#
# Used by:
# - API Routes
# - Services (indirectly)
# - Repositories (indirectly)
#
# What breaks if removed?
# - manual session management everywhere
# - connection leaks become more likely
# - inconsistent transaction handling
#
# Important:
#
# Each request gets its own Session.
#
# Sessions are NOT shared across requests.
# ---------------------------------------------------------------------------

async def get_db():
    """
    FastAPI database dependency.
    """

    async with SessionLocal() as session:
        yield session