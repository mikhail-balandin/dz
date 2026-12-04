from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field


class ShortenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: AnyHttpUrl = Field(max_length=2048)


class ShortenResponse(BaseModel):
    short_id: str
    short_url: str


class URLStats(BaseModel):
    short_id: str
    original_url: str
    created_at: datetime
    click_count: int
