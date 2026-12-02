"""FastAPI entry point."""

import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from . import llm
from .articles import router as articles_router
from .db import init_db
from .opml import router as opml_router
from .other_apps import router as other_apps_router
from .paths import FRONTEND_DIST
from .settings import router as settings_router
from .subscriptions import router as subscriptions_router
from .words import router as words_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    # LiteLLM takes seconds to load; the app opens without waiting for it.
    threading.Thread(target=llm.load, daemon=True).start()
    yield


app = FastAPI(title="sos-my-feed", lifespan=lifespan)
app.include_router(articles_router)
app.include_router(opml_router)
app.include_router(other_apps_router)
app.include_router(settings_router)
app.include_router(subscriptions_router)
app.include_router(words_router)


@app.get("/api/health")
def health() -> dict[str, str]:
    """Lets the desktop shell know the server is ready."""
    return {"status": "ok"}


@app.get("/{path:path}", include_in_schema=False)
def frontend(path: str) -> FileResponse:
    """Serve the built frontend, so the whole app runs from this one server."""
    index = FRONTEND_DIST / "index.html"
    if path.startswith("api/") or not index.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    file = (FRONTEND_DIST / path).resolve()
    if file.is_file() and file.is_relative_to(FRONTEND_DIST.resolve()):
        return FileResponse(file)
    # Any other path is a client-side route; the Vue router takes it from here.
    return FileResponse(index)
