"""The AI model the reader sets up."""
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from .. import llm_settings

router = APIRouter(prefix="/api")


class LLMSettings(BaseModel):
    # "<provider>/<model>" as named by LiteLLM; None when no model is configured.
    model: str | None
    # "app" when saved on the Settings page, "env" when it comes from the LLM_MODEL environment variable.
    source: Literal["app", "env"] | None
    # The key itself is never sent back to the page, only its last characters.
    key_hint: str | None


class LLMSettingsUpdate(BaseModel):
    model: str = Field(min_length=3, max_length=200, pattern=r"^[^/\s]+/\S+$")
    # Empty keeps the key that is already saved.
    api_key: str = Field(default="", max_length=500)


@router.get("/settings/llm", response_model=LLMSettings)
def get_llm_settings() -> dict:
    return llm_settings.get_llm_settings()


@router.put("/settings/llm", response_model=LLMSettings)
def save_llm_settings(body: LLMSettingsUpdate) -> dict:
    return llm_settings.save_llm_settings(body.model, body.api_key)


@router.delete("/settings/llm", response_model=LLMSettings)
def delete_llm_settings() -> dict:
    return llm_settings.delete_llm_settings()


@router.post("/settings/llm/test", status_code=204)
def test_llm_settings() -> None:
    llm_settings.test_llm_settings()
