from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, HttpUrl, field_validator, model_validator


class MissionMilestone(BaseModel):
    model_config = ConfigDict(extra="forbid")

    spacecraft: Literal["Voyager 1", "Voyager 2", "Both"]
    date: date
    title: str
    description: str
    source_url: HttpUrl

    @field_validator("title", "description")
    @classmethod
    def text_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Timeline text cannot be empty.")
        return value.strip()


class TimelineResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: Literal["NASA Voyager Mission Timeline"]
    items: list[MissionMilestone]

    @model_validator(mode="after")
    def items_must_be_chronological(self):
        dates = [item.date for item in self.items]
        if dates != sorted(dates):
            raise ValueError("Timeline milestones must be in chronological order.")
        return self
