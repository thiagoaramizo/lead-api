from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument
from models.lead import ListLeadRequestModel

class LeadRepository:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database["leads"]
        self.counter_collection = database["counter"]

    async def get_next_sequence(self, sequence_name: str) -> int:
        counter = await self.counter_collection.find_one_and_update(
            {"_id": sequence_name},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER
        )
        return counter["seq"]

    async def create(self, lead_data: dict) -> dict:
        result = await self.collection.insert_one(lead_data)
        lead_data["_id"] = result.inserted_id
        return lead_data

    async def get_by_id(self, lead_id) -> Optional[dict]:
        return await self.collection.find_one({"_id": lead_id})

    async def get_by_sequential_id(self, sequential_id: int) -> Optional[dict]:
        return await self.collection.find_one({"sequential_id": sequential_id})

    async def list(self, params: ListLeadRequestModel) -> tuple[List[dict], int]:
        skip = (params.page - 1) * params.page_size
        limit = params.page_size
        sort_field = params.order_by.value
        sort_direction = 1 if params.order_direction.value == "asc" else -1

        cursor = self.collection.find().sort(sort_field, sort_direction).skip(skip).limit(limit)
        items = await cursor.to_list(length=limit)
        total = await self.collection.count_documents({})
        
        return items, total
