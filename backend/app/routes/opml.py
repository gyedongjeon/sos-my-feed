"""Importing and exporting the subscriptions."""
from fastapi import APIRouter, Request, Response
from pydantic import BaseModel

from .. import opml

router = APIRouter(prefix="/api")


class Listed(BaseModel):
    title: str
    url: str


@router.get("/opml")
def export() -> Response:
    return Response(
        opml.export(),
        media_type="text/x-opml",
        headers={"Content-Disposition": 'attachment; filename="sos-my-feed.opml"'},
    )


@router.post("/opml", response_model=list[Listed])
async def read(request: Request) -> list[dict]:
    return opml.read(await request.body())
