"""Reading an article and its pictures."""
from typing import Annotated, Literal, Union

from fastapi import APIRouter, Query, Response
from pydantic import BaseModel, Field

from .. import articles

router = APIRouter(prefix="/api")


class ArticleRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2000)


class TextBlock(BaseModel):
    kind: Literal["paragraph", "heading", "quote"]
    text: str


class ImageBlock(BaseModel):
    kind: Literal["image"]
    src: str
    alt: str
    # The caption; empty when the picture has none.
    text: str


class VideoBlock(BaseModel):
    kind: Literal["video"]
    # A player that can be shown in the reader; empty when the video plays only on the page itself.
    src: str
    # The caption; empty when the video has none.
    text: str


Block = Annotated[Union[TextBlock, ImageBlock, VideoBlock], Field(discriminator="kind")]


class ArticleText(BaseModel):
    # The title of the page; empty when it has none.
    title: str
    # The text of the article in reading order.
    blocks: list[Block]


@router.post("/article", response_model=ArticleText)
def article(body: ArticleRequest) -> dict:
    return articles.article(body.url)


@router.get("/image")
def image(url: str = Query(min_length=1, max_length=2000)) -> Response:
    data, media_type = articles.image(url)
    return Response(content=data, media_type=media_type, headers={"Cache-Control": "max-age=86400"})
