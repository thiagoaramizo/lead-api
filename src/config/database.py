import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from config.settings import settings

logger = logging.getLogger(__name__)

class Database:
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None

    def connect(self):
        logger.info(f"Connecting to MongoDB at: {settings.MONGO_URI}")
        self.client = AsyncIOMotorClient(settings.MONGO_URI)
        self.db = self.client["leads_db"]

    def close(self):
        if self.client:
            self.client.close()

db = Database()

async def get_database() -> AsyncIOMotorDatabase:
    return db.db
