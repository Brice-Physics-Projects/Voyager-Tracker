from fastapi import FastAPI

from voyager_tracker.api.spacecraft import router as spacecraft_router

app = FastAPI(
    title="Voyager Tracker API",
    description="Explore Voyager spacecraft positions, imagery, and mission history.",
    version="0.1.0",
)

app.include_router(spacecraft_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
