from http import HTTPStatus

from httpx import AsyncClient

from app.main import SERVICE_NAME


async def test_root_returns_service_identity(client: AsyncClient) -> None:
    response = await client.get("/")

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"service": SERVICE_NAME}
