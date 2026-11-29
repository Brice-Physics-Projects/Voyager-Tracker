from pydantic import AwareDatetime, BaseModel, ConfigDict


class VoyagerImage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nasa_id: str
    title: str
    description: str | None = None
    date_created: AwareDatetime | None = None
    center: str | None = None
    credit: str | None = None
    source_url: str
    image_url: str
    thumbnail_url: str | None = None


class VoyagerImageResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    spacecraft: str
    source: str
    page: int
    page_size: int
    total_hits: int
    items: list[VoyagerImage]
