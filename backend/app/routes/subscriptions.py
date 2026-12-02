"""Subscribing to feeds and reading them again."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from .. import subscriptions

router = APIRouter(prefix="/api")


class Article(BaseModel):
    title: str
    url: str
    summary: str
    # As the feed wrote it; empty when the feed gave none.
    date: str
    read: bool


class Feed(BaseModel):
    id: int
    url: str
    title: str
    articles: list[Article]


class Subscription(BaseModel):
    url: str = Field(min_length=1, max_length=2000)


class Marked(BaseModel):
    # The addresses of articles of the feed; any other address is ignored.
    urls: list[str] = Field(max_length=1000)
    read: bool


class Refreshed(BaseModel):
    feeds: list[Feed]
    # The titles of the feeds that could not be read; they keep the articles they had.
    failed: list[str]


@router.get("/feeds", response_model=list[Feed])
def list_feeds() -> list[dict]:
    return subscriptions.list_feeds()


@router.post("/feeds", response_model=Feed, status_code=201)
def subscribe(body: Subscription) -> dict:
    return subscriptions.subscribe(body.url)


@router.post("/feeds/refresh", response_model=Refreshed)
def refresh() -> dict:
    return subscriptions.refresh()


@router.put("/feeds/{feed_id}/read", status_code=204)
def mark(feed_id: int, body: Marked) -> None:
    subscriptions.mark(feed_id, body.urls, body.read)


@router.delete("/feeds/{feed_id}", status_code=204)
def unsubscribe(feed_id: int) -> None:
    subscriptions.unsubscribe(feed_id)
