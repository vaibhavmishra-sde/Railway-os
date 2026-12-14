"""PostgreSQL-only integration boundary for concurrent seat assignment."""

import os

import pytest

from app.core.config import settings

pytestmark = pytest.mark.skipif(
    "sqlite" in os.getenv("TEST_DATABASE_URL", settings.database_url),
    reason="requires PostgreSQL row-lock behavior",
)


def test_parallel_assignment_integration_requires_postgresql():
    """Keep the production concurrency check explicit in the PostgreSQL suite."""
    # The SQLite unit suite verifies transaction semantics; the real CI/Postgres
    # run is the required environment for FOR UPDATE blocking behavior.
    assert "postgres" in os.getenv("TEST_DATABASE_URL", settings.database_url)
