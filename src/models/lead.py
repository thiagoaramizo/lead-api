from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator
import re

from models.id import PyObjectId

class LeadModel(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    sequential_id: Optional[int] = Field(default=None, description="Sequential ID")
    name: str = Field(..., description="Lead name")
    email: EmailStr = Field(..., description="Lead email")
    phone: str = Field(..., description="Lead phone (only numbers, 10 or 11 digits)")
    birth_date: Optional[datetime] = Field(default=None, description="Lead birth date")
    created_at: datetime = Field(default_factory=datetime.now, description="Lead creation datetime")
    ip: Optional[str] = Field(default=None, description="Request IP")
    user_agent: Optional[str] = Field(default=None, description="Request User Agent")

class ResponseLeadModel(BaseModel):
    id: int = Field(..., description="Sequential ID")
    name: str = Field(..., description="Lead name")
    email: EmailStr = Field(..., description="Lead email")
    phone: str = Field(..., description="Lead phone")
    birth_date: Optional[str] = Field(default=None, description="Lead birth date (YYYY-MM-DD)")

class CreateLeadModel(BaseModel):
    name: str = Field(
        default=..., 
        description="Lead name", 
        examples=["Thiago Ribeiro"]
    )
    email: EmailStr = Field(
        default=..., 
        description="Lead email", 
        examples=["thiago@example.com"]
    )
    phone: str = Field(
        default=..., 
        description="Lead phone (only numbers, 10 or 11 digits)", 
        examples=["34999999999", "3432323232"]
    )

    @field_validator('phone')
    def validate_phone(cls, v):
        if not re.match(r'^\d{10,11}$', v):
            raise ValueError('Phone number must contain only digits and have 10 or 11 characters')
        return v

class DtoCreateLeadModel(CreateLeadModel):
    ip: str = Field(
        default=..., 
        description="IP address of the request that created this lead"
    )
    user_agent: str = Field(
        default=..., 
        description="User agent of the request that created this lead"
    )

class EnumOrderDirection(str, Enum):
    ASC = "asc"
    DESC = "desc"

class EnumLeadOrderBy(str, Enum):
    SEQUENTIAL_ID = "sequential_id"
    NAME = "name"
    EMAIL = "email"
    PHONE = "phone"
    BIRTH_DATE = "birth_date"

class ListLeadRequestModel(BaseModel):
    page: int = Field(1, description="Page number")
    page_size: int = Field(10, description="Number of items per page")
    order_by: EnumLeadOrderBy = Field(EnumLeadOrderBy.SEQUENTIAL_ID, description="Order by field")
    order_direction: EnumOrderDirection = Field(EnumOrderDirection.DESC, description="Order direction (asc or desc)")

class ListLeadResponseModel(BaseModel):
    items: list[ResponseLeadModel] = Field(..., description="List of leads")
    page: int = Field(..., description="Page number")
    page_size: int = Field(..., description="Number of items per page")
    total: int = Field(..., description="Total number of leads")
