"""Shared test fixtures.

Slice 2 extends this module with the async session fixture that rolls back
after every test and with the seeded-user helper. Tests must take their
resources from here rather than constructing engines or clients of their own.
"""

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

TEST_BASE_URL = "http://test"


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """An HTTP client speaking to the application in-process, without a server."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url=TEST_BASE_URL) as async_client:
        yield async_client
