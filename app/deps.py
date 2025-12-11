from motor.motor_asyncio import AsyncIOMotorClient
from .config import settings

# Will be assigned during startup in main.py
mongo_client: AsyncIOMotorClient | None = None

def get_master_db():
    assert mongo_client is not None, "Mongo client not initialized"
    return mongo_client[settings.MASTER_DB]

def get_mongo_client():
    assert mongo_client is not None, "Mongo client not initialized"
    return mongo_client
