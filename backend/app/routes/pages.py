"""The library: pages from no feed, kept with their text."""
from fastapi import APIRouter
from pydantic import BaseModel, Field, StrictBool, StrictFloat, StrictInt

from .. import pages
from .articles import ArticleText

router = APIRouter(prefix="/api")


class PageToSave(BaseModel):
    url: str = Field(min_length=1, max_length=2000)
    # The title to keep it under, such as that of its feed; empty takes the page's own.
    title: str = Field(default="", max_length=500)


class SavedPage(BaseModel):
    id: int
    url: str
    # The title the page gave itself; empty when it gave none.
    title: str
    read: bool
    saved_at: str
    # How far it was read, from 0 (its start) to 1 (its end).
    position: float


class PageMarked(BaseModel):
    read: StrictBool


class PagePlace(BaseModel):
    position: StrictFloat | StrictInt = Field(ge=0, le=1)


@router.get("/pages", response_model=list[SavedPage])
def list_pages() -> list[dict]:
    return pages.list_pages()


@router.post("/pages", response_model=SavedPage, status_code=201)
def save_page(body: PageToSave) -> dict:
    return pages.save_page(body.url, body.title)


@router.get("/pages/{page_id}/text", response_model=ArticleText)
def page_text(page_id: int) -> dict:
    return pages.page_text(page_id)


@router.put("/pages/{page_id}/read", status_code=204)
def mark_page(page_id: int, body: PageMarked) -> None:
    pages.mark_page(page_id, body.read)


@router.put("/pages/{page_id}/position", status_code=204)
def place_page(page_id: int, body: PagePlace) -> None:
    pages.place_page(page_id, body.position)


@router.delete("/pages/{page_id}", status_code=204)
def remove_page(page_id: int) -> None:
    pages.remove_page(page_id)
