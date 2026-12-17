from pydantic import BaseModel, Field


class Health(BaseModel):
    status: str
    model_loaded: bool
    rows: int
    model_version: str


class GroupStats(BaseModel):
    group: str
    count: int
    median: float | None
    mean: float | None
    missing_rate: float


class FeatureImportance(BaseModel):
    feature: str
    importance: float


class PredictIn(BaseModel):
    shape_area: float = Field(gt=0, le=1e7)
    shape_leng: float = Field(gt=0, le=1e6)
    year: int = Field(ge=1900, le=2025)
    family_freq: float = Field(ge=0, le=1)
    citation_len: int = Field(ge=0, le=10000)
    citation_words: int = Field(ge=0, le=1000)


class PredictOut(BaseModel):
    prediction: float
    model_version: str
