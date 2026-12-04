"""The directory of feeds the app knows, by language."""
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from .. import directory, recommendations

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


class Interests(BaseModel):
    language: Language
    # What the reader likes to read, in their own words.
    interests: str = Field(min_length=1, max_length=500)


class Recommended(DirectoryFeed):
    reason: str


@router.post("/directory/recommend", response_model=list[Recommended])
def recommend(body: Interests) -> list[dict]:
    """Feeds the AI model recommends for what the reader likes to read, each with why."""
    return recommendations.recommend(body.interests, body.language)
