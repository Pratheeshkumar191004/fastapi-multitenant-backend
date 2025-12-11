import re
from datetime import datetime

def slugify(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s)
    return s.strip("_")

def now_iso():
    return datetime.utcnow().isoformat()

async def copy_collection(source_col, target_col):
    async for doc in source_col.find({}):
        await target_col.insert_one(doc)
