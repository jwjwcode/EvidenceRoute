from pydantic import BaseModel, Field, model_validator
from typing import Literal

class TaskRequest(BaseModel):
    schema_version: str = Literal["0.1"]
    job_id: str = Field(min_length=1)
    job_type: str = Field(min_length=1)
    max_cost_usd: float = Field(ge=0)
    max_latency_seconds: float = Field(gt=0)
    media_uri: str = Field(min_length=1)
    target_label: str | None = None
    sop_steps: list[str] | None = None

    @model_validator(mode="after")
    def validate_sop_steps(cls, values: "TaskRequest") -> "TaskRequest":
        if values.job_type == "video sop" and not values.sop_steps:
            raise ValueError("sop_steps must be provided when job_type is 'video sop'")
        return values
    @model_validator(mode="after")
    def validate_target_label(cls, values: "TaskRequest") -> "TaskRequest":
        if values.job_type == "image recognition" and not values.target_label:
            raise ValueError("target_label must be provided when job_type is 'image recognition'")
        return values