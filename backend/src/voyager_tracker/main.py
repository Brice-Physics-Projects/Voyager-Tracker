from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from voyager_tracker.api.images import router as images_router
from voyager_tracker.api.spacecraft import router as spacecraft_router
from voyager_tracker.api.timeline import router as timeline_router
from voyager_tracker.core.config import frontend_origins


def create_app() -> FastAPI:
    application = FastAPI(
        title="Voyager Tracker API",
        description=(
            "Explore Voyager spacecraft positions, imagery, and mission history."
        ),
        version="0.1.0",
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(frontend_origins()),
        allow_credentials=False,
        allow_methods=["GET", "OPTIONS"],
        allow_headers=["*"],
    )
    application.include_router(spacecraft_router)
    application.include_router(images_router)
    application.include_router(timeline_router)

    @application.get("/health")
    def health_check():
        return {"status": "ok"}

    return application


app = create_app()
