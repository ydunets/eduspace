"""Application entry point.

Slice 1 exposes only the service identity, which is enough to prove that the
application boots, that the async test client reaches it, and that the quality
gate runs against real code. Slice 2 replaces this with a health endpoint that
reads through the async database engine.
"""

from fastapi import FastAPI
from pydantic import BaseModel

SERVICE_NAME = "eduspace-api"


class ServiceRead(BaseModel):
    """Identity of the running service."""

    service: str


app = FastAPI(title=SERVICE_NAME)


@app.get("/")
async def read_service() -> ServiceRead:
    return ServiceRead(service=SERVICE_NAME)
