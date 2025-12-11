from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from .config import settings
from . import deps
from .routes import org, admin

app = FastAPI(title="Multi-tenant FastAPI (Mongo)")

app.include_router(org.router)
app.include_router(admin.router)

@app.on_event("startup")
async def startup_event():
    deps.mongo_client = AsyncIOMotorClient(settings.MONGO_URI)
    master_db = deps.get_master_db()
    # ensure indexes
    await master_db["organizations"].create_index("org_slug", unique=True)
    await master_db["admin_users"].create_index([("email", 1)], unique=True)

@app.on_event("shutdown")
async def shutdown_event():
    if deps.mongo_client is not None:
        deps.mongo_client.close()
