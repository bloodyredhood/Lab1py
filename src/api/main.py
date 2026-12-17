from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from src.api import service
from src.api.schemas import Health, PredictIn, PredictOut, GroupStats, FeatureImportance


@asynccontextmanager
async def lifespan(app):
    service.load()
    yield


app = FastAPI(title="Сервис набора", lifespan=lifespan)


@app.get("/health", response_model=Health)
def health():
    return service.health()


@app.get("/groups/{name}/stats", response_model=GroupStats)
def group_stats(name: str):
    res = service.group_stats(name)
    if res is None:
        raise HTTPException(404, "Группа не найдена")
    return res


@app.get("/features/top", response_model=list[FeatureImportance])
def top_features(limit: int = 10):
    return service.top_features(limit)


@app.post("/predict", response_model=PredictOut)
def predict(item: PredictIn):
    if not service.model_ready():
        raise HTTPException(503, "Модель не загружена")
    return service.predict(item)
