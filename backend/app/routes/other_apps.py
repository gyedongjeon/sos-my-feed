"""The other apps of the SOS series."""
from fastapi import APIRouter, Query
from pydantic import BaseModel

from .. import other_apps

router = APIRouter(prefix="/api")


class OtherApp(BaseModel):
    slug: str
    name: str
    tagline: str
    summary: str
    url: str
    icon: str | None = None
    platforms: list[str] = []


@router.get("/other-apps", response_model=list[OtherApp])
def list_other_apps(locale: str = Query(pattern=r"^[a-z]{2}(-[a-z]{2,8})?$")) -> list[dict]:
    return other_apps.other_apps(locale)
