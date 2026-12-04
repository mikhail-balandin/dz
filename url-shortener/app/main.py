from fastapi import FastAPI

app = FastAPI(title="URL Shortener", version="1.0.0")

@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    """Проверить доступность сервиса."""
    return {"status": "ok"}
