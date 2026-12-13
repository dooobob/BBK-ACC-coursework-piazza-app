from fastapi import FastAPI

import models
from database import engine
from routers import auth, posts, topics


def create_app(db_engine=engine):
    models.Base.metadata.create_all(bind=db_engine)
    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    app.include_router(posts.router, prefix="/posts")
    app.include_router(topics.router, prefix="/topics")

    @app.get("/")
    def home():
        return {"message": "app is running"}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
