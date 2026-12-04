from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse

from app.config import BASE_URL, DATABASE_PATH, SHORT_ID_LENGTH
from app.database import URLRepository
from app.schemas import ShortenRequest, ShortenResponse, URLStats


repository = URLRepository(DATABASE_PATH, SHORT_ID_LENGTH)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    repository.initialize()
    yield


app = FastAPI(title="URL Shortener", version="1.0.0", lifespan=lifespan)


def get_url_or_404(short_id: str) -> dict[str, Any]:
    url_data = repository.get(short_id)
    if url_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сокращённая ссылка не найдена",
        )
    return url_data


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    """Проверить доступность сервиса."""
    return {"status": "ok"}


@app.post(
    "/shorten",
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["urls"],
)
def shorten_url(data: ShortenRequest) -> dict[str, str]:
    """Создать короткую ссылку для полного URL."""
    url_data = repository.create(str(data.url))
    short_id = url_data["short_id"]
    return {"short_id": short_id, "short_url": f"{BASE_URL}/{short_id}"}


@app.get("/stats/{short_id}", response_model=URLStats, tags=["urls"])
def get_url_stats(short_id: str) -> dict[str, Any]:
    """Получить информацию о сокращённой ссылке."""
    return get_url_or_404(short_id)


@app.get("/{short_id}", include_in_schema=False)
def redirect_to_url(short_id: str) -> RedirectResponse:
    """Перенаправить на полный URL и учесть переход."""
    url_data = repository.register_visit(short_id)
    if url_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сокращённая ссылка не найдена",
        )
    return RedirectResponse(
        url=url_data["original_url"],
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )
