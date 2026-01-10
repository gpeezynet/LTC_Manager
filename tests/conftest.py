"""
Pytest configuration and fixtures for SliceFoundry Studio tests.
"""

import pytest
from fastapi.testclient import TestClient

from studio.app import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)
