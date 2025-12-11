from fastapi import APIRouter, HTTPException
from starlette.status import HTTP_401_UNAUTHORIZED
from ..models import AdminLogin, TokenResponse
from ..deps import get_master_db
from ..auth import verify_password, create_access_token

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/login", response_model=TokenResponse)
async def admin_login(payload: AdminLogin):
    master_db = get_master_db()
    admin = await master_db["admin_users"].find_one({"email": payload.email})
    if not admin:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    ok = verify_password(payload.password, admin["password_hash"])
    if not ok:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(data={"admin_id": str(admin["_id"]), "org_slug": admin["org_slug"]})
    return {"access_token": token}
