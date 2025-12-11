from fastapi import APIRouter, Depends, HTTPException, Header
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND, HTTP_403_FORBIDDEN
from ..models import OrgCreate, OrgResponse, OrgUpdate
from ..deps import get_master_db, get_mongo_client
from ..utils import slugify, now_iso, copy_collection
from ..auth import hash_password, decode_access_token
from typing import Optional

router = APIRouter(prefix="/org", tags=["org"])

def _require_token(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(HTTP_403_FORBIDDEN, "Missing Authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise HTTPException(HTTP_403_FORBIDDEN, "Invalid auth scheme")
    return token

@router.post("/create", response_model=OrgResponse)
async def create_org(payload: OrgCreate):
    master_db = get_master_db()

    org_slug = slugify(payload.organization_name)
    if not org_slug:
        raise HTTPException(HTTP_400_BAD_REQUEST, "Invalid organization name")

    existing = await master_db["organizations"].find_one({"org_slug": org_slug})
    if existing:
        raise HTTPException(HTTP_400_BAD_REQUEST, "Organization already exists")

    collection_name = f"org_{org_slug}"

    client = get_mongo_client()
    tenant_db = client[master_db.name]
    tenant_col = tenant_db[collection_name]
    await tenant_col.insert_one({"_meta": {"created_at": now_iso()}})

    admin_doc = {
        "org_slug": org_slug,
        "email": payload.email,
        "password_hash": hash_password(payload.password),
        "created_at": now_iso()
    }
    admin_res = await master_db["admin_users"].insert_one(admin_doc)
    admin_id = admin_res.inserted_id

    org_doc = {
        "organization_name": payload.organization_name,
        "org_slug": org_slug,
        "collection_name": collection_name,
        "admin_id": admin_id,
        "created_at": now_iso(),
    }

    await master_db["organizations"].insert_one(org_doc)

    return {
        "organization_name": org_doc["organization_name"],
        "org_slug": org_slug,
        "collection_name": collection_name,
        "admin_id": str(admin_id),
        "created_at": org_doc["created_at"],
    }

@router.get("/get", response_model=OrgResponse)
async def get_org(name: str):
    master_db = get_master_db()
    org_slug = slugify(name)
    org = await master_db["organizations"].find_one({"org_slug": org_slug})
    if not org:
        raise HTTPException(HTTP_404_NOT_FOUND, "Organization not found")

    return {
        "organization_name": org["organization_name"],
        "org_slug": org["org_slug"],
        "collection_name": org["collection_name"],
        "admin_id": str(org["admin_id"]),
        "created_at": org.get("created_at"),
    }

@router.put("/update", response_model=OrgResponse)
async def update_org(payload: OrgUpdate, token: str = Depends(_require_token)):
    master_db = get_master_db()
    token_data = decode_access_token(token)
    if not token_data.org_slug:
        raise HTTPException(HTTP_403_FORBIDDEN, "Invalid token")

    org = await master_db["organizations"].find_one({"org_slug": token_data.org_slug})
    if not org:
        raise HTTPException(HTTP_404_NOT_FOUND, "Organization not found")

    new_slug = slugify(payload.organization_name)
    if new_slug != token_data.org_slug:
        exists = await master_db["organizations"].find_one({"org_slug": new_slug})
        if exists:
            raise HTTPException(HTTP_400_BAD_REQUEST, "Target organization name already taken")

        old_collection = org["collection_name"]
        new_collection = f"org_{new_slug}"

        client = get_mongo_client()
        tenant_db = client[master_db.name]
        old_col = tenant_db[old_collection]
        new_col = tenant_db[new_collection]

        await copy_collection(old_col, new_col)
        await old_col.drop()

        await master_db["organizations"].update_one({"_id": org["_id"]}, {"$set": {
            "organization_name": payload.organization_name,
            "org_slug": new_slug,
            "collection_name": new_collection,
            "updated_at": now_iso()
        }})

        await master_db["admin_users"].update_many({"org_slug": token_data.org_slug}, {"$set": {"org_slug": new_slug}})

        org = await master_db["organizations"].find_one({"org_slug": new_slug})

    if payload.email or payload.password:
        update_fields = {}
        if payload.email:
            update_fields["email"] = payload.email
        if payload.password:
            update_fields["password_hash"] = hash_password(payload.password)
        await master_db["admin_users"].update_one({"org_slug": org["org_slug"]}, {"$set": update_fields})

    return {
        "organization_name": org["organization_name"],
        "org_slug": org["org_slug"],
        "collection_name": org["collection_name"],
        "admin_id": str(org["admin_id"]),
        "created_at": org.get("created_at"),
    }

@router.delete("/delete")
async def delete_org(name: str, token: str = Depends(_require_token)):
    master_db = get_master_db()
    token_data = decode_access_token(token)
    if not token_data.org_slug:
        raise HTTPException(HTTP_403_FORBIDDEN, "Invalid token")

    requested_slug = slugify(name)
    if requested_slug != token_data.org_slug:
        raise HTTPException(HTTP_403_FORBIDDEN, "Cannot delete another organization")

    org = await master_db["organizations"].find_one({"org_slug": requested_slug})
    if not org:
        raise HTTPException(HTTP_404_NOT_FOUND, "Organization not found")

    client = get_mongo_client()
    tenant_db = client[master_db.name]
    await tenant_db[org["collection_name"]].drop()
    await master_db["admin_users"].delete_many({"org_slug": requested_slug})
    await master_db["organizations"].delete_one({"org_slug": requested_slug})

    return {"status": "deleted", "org_slug": requested_slug}
