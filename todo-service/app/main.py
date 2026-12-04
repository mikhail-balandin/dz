from fastapi import FastAPI


app = FastAPI(title="ToDo Service", version="1.0.0")


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
