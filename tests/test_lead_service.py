import pytest
from unittest.mock import AsyncMock
from datetime import datetime
from services.lead_service import LeadService
from models.lead import DtoCreateLeadModel, ListLeadRequestModel, EnumLeadOrderBy, EnumOrderDirection
from fastapi import HTTPException

@pytest.fixture
def mock_repository():
    return AsyncMock()

@pytest.fixture
def mock_birth_date_client():
    return AsyncMock()

@pytest.fixture
def service(mock_repository, mock_birth_date_client):
    return LeadService(repository=mock_repository, birth_date_client=mock_birth_date_client)

@pytest.mark.asyncio
async def test_create_lead_invalid_phone(service):
    # Arrange
    with pytest.raises(ValueError):
        DtoCreateLeadModel(
            name="Test Lead",
            email="test@example.com",
            phone="123", # Invalid phone (too short)
            ip="127.0.0.1",
            user_agent="pytest"
        )

    with pytest.raises(ValueError):
        DtoCreateLeadModel(
            name="Test Lead",
            email="test@example.com",
            phone="abc1234567", # Invalid phone (not numeric)
            ip="127.0.0.1",
            user_agent="pytest"
        )

@pytest.mark.asyncio
async def test_create_lead(service, mock_repository, mock_birth_date_client):
    # Arrange
    lead_input = DtoCreateLeadModel(
        name="Test Lead",
        email="test@example.com",
        phone="1234567890",
        ip="127.0.0.1",
        user_agent="pytest"
    )
    
    mock_repository.get_next_sequence.return_value = 1
    
    # Mock external fetch_birth_date
    mock_birth_date_client.fetch_birth_date.return_value = "1990-01-01"
    
    expected_created_at = datetime(2025, 1, 1, 12, 0, 0)
    # Mock datetime.now to return consistent time if needed, but logic uses datetime.now() inside.
    # We can check if created_at is present.
    
    mock_repository.create.return_value = {
        "_id": "some_id",
        "sequential_id": 1,
        "name": "Test Lead",
        "email": "test@example.com",
        "phone": "1234567890",
        "birth_date": datetime(1990, 1, 1),
        "created_at": expected_created_at
    }

    # Act
    result = await service.create_lead(lead_input)

    # Assert
    assert result.id == 1
    assert result.name == "Test Lead"
    assert result.email == "test@example.com"
    assert result.birth_date == "1990-01-01"
    
    mock_repository.get_next_sequence.assert_called_once_with("lead_id")
    mock_birth_date_client.fetch_birth_date.assert_called_once_with("1")
    mock_repository.create.assert_called_once()

@pytest.mark.asyncio
async def test_get_lead_found(service, mock_repository):
    # Arrange
    lead_id = 1
    mock_repository.get_by_sequential_id.return_value = {
        "_id": "some_id",
        "sequential_id": 1,
        "name": "Test Lead",
        "email": "test@example.com",
        "phone": "9876543210",
        "birth_date": None,
        "created_at": datetime.now()
    }

    # Act
    result = await service.get_lead(lead_id)

    # Assert
    assert result.id == 1
    assert result.name == "Test Lead"
    mock_repository.get_by_sequential_id.assert_called_once_with(lead_id)

@pytest.mark.asyncio
async def test_get_lead_not_found(service, mock_repository):
    # Arrange
    lead_id = 999
    mock_repository.get_by_sequential_id.return_value = None

    # Act & Assert
    with pytest.raises(HTTPException) as exc:
        await service.get_lead(lead_id)
    
    assert exc.value.status_code == 404
    mock_repository.get_by_sequential_id.assert_called_once_with(lead_id)

@pytest.mark.asyncio
async def test_list_leads(service, mock_repository):
    # Arrange
    params = ListLeadRequestModel(
        page=1,
        page_size=10,
        order_by=EnumLeadOrderBy.SEQUENTIAL_ID,
        order_direction=EnumOrderDirection.DESC
    )
    
    mock_items = [
        {
            "_id": "id1",
            "sequential_id": 1,
            "name": "Lead 1",
            "email": "l1@example.com",
            "phone": "9876543210",
            "created_at": datetime.now()
        },
        {
            "_id": "id2",
            "sequential_id": 2,
            "name": "Lead 2",
            "email": "l2@example.com",
            "phone": "9876543210",
            "created_at": datetime.now()
        }
    ]
    mock_total = 2
    
    mock_repository.list.return_value = (mock_items, mock_total)

    # Act
    result = await service.list_leads(params)

    # Assert
    assert len(result.items) == 2
    assert result.total == 2
    assert result.page == 1
    assert result.page_size == 10
    mock_repository.list.assert_called_once_with(params)
