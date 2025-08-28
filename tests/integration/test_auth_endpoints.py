import pytest
import sys
from pathlib import Path
from httpx import AsyncClient

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class TestAuthEndpoints:
    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient, test_user_data):
        response = await client.post("/auth/register", json=test_user_data)

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client: AsyncClient, test_user_data):
        await client.post("/auth/register", json=test_user_data)
        response = await client.post("/auth/register", json=test_user_data)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_register_invalid_email(self, client: AsyncClient):
        invalid_user_data = {
            "email": "invalid-email",
            "password": "testpassword123"
        }
        response = await client.post("/auth/register", json=invalid_user_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_current_user_success(self, client: AsyncClient, test_user_data):
        await client.post("/auth/register", json=test_user_data)
        login_response = await client.post("/auth/login", json=test_user_data)
        access_token = login_response.json()["access_token"]

        response = await client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["is_active"] is True
