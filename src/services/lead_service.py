from datetime import datetime
from fastapi import Depends, HTTPException, status
from models.lead import DtoCreateLeadModel, LeadModel, ListLeadRequestModel, ListLeadResponseModel, ResponseLeadModel
from repositories.lead_repository import LeadRepository
from config.database import get_database
from motor.motor_asyncio import AsyncIOMotorDatabase
from integrations.birth_date_client.dummyjson_implement import BirthDateClient, get_birth_date_client

def get_lead_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> LeadRepository:
    return LeadRepository(db)

class LeadService:
    def __init__(self, repository: LeadRepository, birth_date_client: BirthDateClient):
        self.repository = repository
        self.birth_date_client = birth_date_client

    async def create_lead(self, lead_in: DtoCreateLeadModel) -> ResponseLeadModel:
        
        lead_dict = lead_in.model_dump()
        
        sequential_id = await self.repository.get_next_sequence("lead_id")
        lead_dict["sequential_id"] = sequential_id
        lead_dict["created_at"] = datetime.now()

        # External Integration to fetch birth date
        birth_date_str = await self.birth_date_client.fetch_birth_date(str(sequential_id))
        if birth_date_str:
            try:
                lead_dict["birth_date"] = datetime.strptime(birth_date_str, "%Y-%m-%d")
            except ValueError:
                pass # Seria interessante logar essa situação
        else:
            lead_dict["birth_date"] = None

        
        created_lead_dict = await self.repository.create(lead_dict)
        return self._map_lead_to_response(LeadModel(**created_lead_dict))

    async def list_leads(self, params: ListLeadRequestModel) -> ListLeadResponseModel:
        items_dict, total = await self.repository.list(params)
        items = [self._map_lead_to_response(LeadModel(**item)) for item in items_dict]
        
        return ListLeadResponseModel(
            items=items,
            page=params.page,
            page_size=params.page_size,
            total=total
        )

    async def get_lead(self, sequential_id: int) -> ResponseLeadModel:
        lead_dict = await self.repository.get_by_sequential_id(sequential_id)
        if not lead_dict:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Lead with sequential_id {sequential_id} not found")
        return self._map_lead_to_response(LeadModel(**lead_dict))

    def _map_lead_to_response(self, lead: LeadModel) -> ResponseLeadModel:
        return ResponseLeadModel(
            id=lead.sequential_id,
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            birth_date=lead.birth_date.strftime("%Y-%m-%d") if lead.birth_date else None
        )

def get_lead_service(
    repository: LeadRepository = Depends(get_lead_repository),
    birth_date_client: BirthDateClient = Depends(get_birth_date_client)
) -> LeadService:
    return LeadService(repository, birth_date_client)
