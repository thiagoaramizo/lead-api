from fastapi import APIRouter, Depends, status, Query, Request
from services.lead_service import LeadService, get_lead_service
from models.lead import CreateLeadModel, ListLeadRequestModel, ListLeadResponseModel, EnumLeadOrderBy, EnumOrderDirection, ResponseLeadModel, DtoCreateLeadModel

router = APIRouter(prefix="/leads", tags=["Leads"])

@router.post("/", response_description="Add new lead", response_model=ResponseLeadModel, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead: CreateLeadModel,
    request: Request,
    service: LeadService = Depends(get_lead_service)
):
    leadDto = DtoCreateLeadModel(
        name=lead.name,
        email=lead.email,
        phone=lead.phone,
        ip=request.client.host if request.client else "0.0.0.0",
        user_agent=request.headers.get('user-agent') or "Unknown"
    )
    return await service.create_lead(leadDto)

@router.get("/", response_description="List all leads", response_model=ListLeadResponseModel)
async def list_leads(
    page: int = Query(1, description="Page number", gt=0),
    page_size: int = Query(10, description="Number of items per page", gt=0),
    order_by: EnumLeadOrderBy = Query(EnumLeadOrderBy.SEQUENTIAL_ID, description="Order by field"),
    order_direction: EnumOrderDirection = Query(EnumOrderDirection.DESC, description="Order direction (asc or desc)"),
    service: LeadService = Depends(get_lead_service)
):
    # Constrói o modelo de request a partir dos query params
    params = ListLeadRequestModel(
        page=page,
        page_size=page_size,
        order_by=order_by,
        order_direction=order_direction
    )
    return await service.list_leads(params)

@router.get("/{sequential_id}", response_description="Get a lead by sequential_id", response_model=ResponseLeadModel)
async def get_lead(
    sequential_id: int,
    service: LeadService = Depends(get_lead_service)
):
    return await service.get_lead(sequential_id)