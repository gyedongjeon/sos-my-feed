"""The directory of feeds the app knows, by language."""
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from .. import directory

router = APIRouter(prefix="/api")

Language = Literal[
    "en", "ko", "ja", "zh-Hans", "zh-Hant", "es", "fr", "de", "it", "pt",
    "pl", "ru", "uk", "tr", "vi", "th", "id", "hi", "bn",
]


class DirectoryFeed(BaseModel):
    title: str
    url: str
    language: str
    kind: str
    topics: list[str]
    about: str
    featured: bool


@router.get("/directory", response_model=list[DirectoryFeed])
def list_directory(language: Language, featured: bool = False) -> list[dict]:
    """The feeds in a language; only the popular ones, to start from, when `featured`."""
    return [feed for feed in directory.feeds(language) if feed["featured"] or not featured]
