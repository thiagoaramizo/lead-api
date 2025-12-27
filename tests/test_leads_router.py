import pytest
from httpx import AsyncClient, ASGITransport
from main import app
from services.lead_service import get_lead_service, LeadService
from models.lead import LeadModel, ListLeadResponseModel, ResponseLeadModel
from unittest.mock import AsyncMock
from datetime import datetime

from integrations.fetch_birth_date.fetch_birth_date import get_birth_date_client

# Mock service
mock_service = AsyncMock(spec=LeadService)
mock_birth_date_client = AsyncMock()

def override_get_lead_service():
    return mock_service

def override_get_birth_date_client():
    return mock_birth_date_client

app.dependency_overrides[get_lead_service] = override_get_lead_service
app.dependency_overrides[get_birth_date_client] = override_get_birth_date_client

@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_create_lead_endpoint(client):
    # Arrange
    payload = {
        "name": "Router Test",
        "email": "router@test.com",
        "phone": "9876543210"
    }
    
    mock_response = ResponseLeadModel(
        id=10,
        name="Router Test",
        email="router@test.com",
        phone="9876543210",
        birth_date="2024-01-01"
    )
    
    mock_service.create_lead.return_value = mock_response

    # Act
    response = await client.post("/leads/", json=payload)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 10
    assert data["name"] == "Router Test"
    mock_service.create_lead.assert_called_once()

@pytest.mark.asyncio
async def test_list_leads_endpoint(client):
    # Arrange
    mock_response = ListLeadResponseModel(
        items=[],
        page=1,
        page_size=10,
        total=0
    )
    mock_service.list_leads.return_value = mock_response

    # Act
    response = await client.get("/leads/?page=1&page_size=10")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0
    mock_service.list_leads.assert_called_once()

@pytest.mark.asyncio
async def test_get_lead_endpoint(client):
    # Arrange
    lead_id = 10
    mock_response = ResponseLeadModel(
        id=lead_id,
        name="Get Lead",
        email="get@test.com",
        phone="9876543210",
        birth_date="2024-01-01"
    )
    mock_service.get_lead.return_value = mock_response

    # Act
    response = await client.get(f"/leads/{lead_id}")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == lead_id
    mock_service.get_lead.assert_called_once_with(lead_id)
