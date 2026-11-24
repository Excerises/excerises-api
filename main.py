import logging
import uvicorn
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI
from scalar_fastapi import add_scalar_reference

from app.core.ai import (
    load_exercise_recommendation_model,
    load_fitness_classification_model,
)
from app.core.disk import initialize_s3_bucket
from app.database.schemas import Base
from app.middleware import add_middleware
from app.modules.admin.dashboard.router import router as admin_dashboard_router
from app.modules.admin.exercises.router import router as admin_exercises_router
from app.modules.admin.news.router import router as admin_news_router
from app.modules.admin.notifications.router import router as admin_notifications_router
from app.modules.admin.user.router import router as admin_user_router
from app.modules.auth.router import router as auth_router
from app.modules.news.router import router as news_router
from app.core import config, logger
from app.database.connection import engine
from app.modules.profile.router import router as profile_router
from app.modules.notifications.router import router as notifications_router
from app.modules.public.router import router as public_router
from app.modules.exercises.router import router as exercises_router
from app.modules.session.router import router as session_router
from app.modules.storage.router import router as storage_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        logger.log.info("Tables synchronized")

        try:
            load_fitness_classification_model()
            load_exercise_recommendation_model()
            initialize_s3_bucket()
        except Exception as _:
            pass
    yield


app = FastAPI(title="Excerises", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(public_router)
app.include_router(auth_router)
app.include_router(notifications_router)
app.include_router(profile_router)
app.include_router(session_router)
app.include_router(exercises_router)
app.include_router(admin_user_router)
app.include_router(admin_dashboard_router)
app.include_router(admin_exercises_router)
app.include_router(admin_news_router)
app.include_router(admin_notifications_router)
app.include_router(news_router)
app.include_router(storage_router)

add_scalar_reference(
    app,
    route="/scalar",
)

add_middleware(app)


@app.get("/")
def hello_world():
    return {"message": "Hello from Excerises!"}


if __name__ == "__main__":
    logger.log.info(
        f"Application running in http://localhost:{config.settings.APP_PORT}"
    )
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=config.settings.APP_PORT,
        reload=True,
        log_level=logging.ERROR,
    )
