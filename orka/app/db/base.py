"""
Prerequiste: (Refer Docs\Concept_Notes\ORM and SQLAlchemy.docx & Docs\Concept_Notes\What is Alembic )

what is this file about?:
SQLAlchemy Declarative Base.

Purpose:
- Acts as the parent class for all ORM models.
- Maintains a central metadata registry.
- Allows SQLAlchemy and Alembic to discover database tables.

Every database model in ORKA will inherit from this class.

Example:

class Job(Base):
    ...
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Root ORM base class.

    SQLAlchemy automatically registers all subclasses
    into a shared metadata registry.
    """

    pass



# -----------------------------------------------------------------------------
# Why Base.metadata Matters
#
# Every ORM model inherits from Base:
#
#     class Job(Base):
#         ...
#
#     class User(Base):
#         ...
#
# SQLAlchemy automatically registers all models into:
#
#     Base.metadata
#
# Think of Base.metadata as the application's master schema registry.
#
# Mental Model:
#
#     Base.metadata
#           ↓
#       Job Table
#       User Table
#       Log Table
#       ...
#
# This metadata contains information about:
# - tables
# - columns
# - relationships
# - constraints
#
# Later, Alembic (database migration tool) uses Base.metadata to discover:
# - what tables exist
# - what columns exist
# - what schema changes need migration
#
# Without Base.metadata:
# - ORM model registration breaks
# - schema discovery breaks
# - migration generation breaks
#
# In short:
# Base.metadata is the central registry that describes the entire database
# schema known to the application.
# -----------------------------------------------------------------------------