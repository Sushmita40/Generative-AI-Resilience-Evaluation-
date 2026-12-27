"""
Database Package for Adversarial & Benign LLM Robustness Framework.
Provides SQLite connection management, schema initialization, and repository CRUD APIs.
"""

from database.connection import db, DatabaseConnection
from database.repository import repository, DatabaseRepository

__all__ = [
    "db",
    "DatabaseConnection",
    "repository",
    "DatabaseRepository",
]
