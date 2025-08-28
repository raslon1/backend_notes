import pytest
import sys
from pathlib import Path
from httpx import AsyncClient

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class TestNotesEndpoints:

    async def get_auth_headers(self, client: AsyncClient, test_user_data):
        await client.post("/auth/register", json=test_user_data)
        login_response = await client.post("/auth/login", json=test_user_data)
        access_token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {access_token}"}

    @pytest.mark.asyncio
    async def test_create_note_success(self, client: AsyncClient, test_user_data, test_note_data):
        headers = await self.get_auth_headers(client, test_user_data)

        response = await client.post("/notes/", json=test_note_data, headers=headers)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == test_note_data["title"]
        assert data["content"] == test_note_data["content"]
        assert "id" in data
        assert "user_id" in data
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_create_note_unauthorized(self, client: AsyncClient, test_note_data):
        response = await client.post("/notes/", json=test_note_data)

        assert response.status_code == 403  # Forbidden

    @pytest.mark.asyncio
    async def test_create_note_invalid_token(self, client: AsyncClient, test_note_data):
        headers = {"Authorization": "Bearer invalid_token"}
        response = await client.post("/notes/", json=test_note_data, headers=headers)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_user_notes_success(self, client: AsyncClient, test_user_data, test_note_data):
        headers = await self.get_auth_headers(client, test_user_data)

        await client.post("/notes/", json=test_note_data, headers=headers)
        await client.post("/notes/", json={
            "title": "Second Note",
            "content": "Second note content"
        }, headers=headers)

        response = await client.get("/notes/", headers=headers)

        assert response.status_code == 200
        data = response.json()
        assert "notes" in data
        assert "total" in data
        assert data["total"] == 2
        assert len(data["notes"]) == 2
