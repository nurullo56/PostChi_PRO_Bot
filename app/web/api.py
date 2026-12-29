from pathlib import Path
from typing import Any

from fastapi import Cookie, Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse

from app.core.config import Settings
from app.core.security import sign, verify
from app.repositories.statistics_repo import StatisticsRepository

PAGE = Path(__file__).with_name("index.html")


def create_app(settings: Settings, repo: StatisticsRepository) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    def current_user(session: str = Cookie("")) -> int:
        user_id = verify(settings.secret, "session", session)
        if user_id is None:
            raise HTTPException(401, "Botda /panel bosing")
        return user_id

    @app.get("/login")
    async def login(token: str) -> RedirectResponse:
        user_id = verify(settings.secret, "login", token)
        if user_id is None:
            raise HTTPException(401, "Havola eskirgan")
        response = RedirectResponse("/")
        response.set_cookie(
            "session", sign(settings.secret, "session", user_id, 86400),
            max_age=86400, httponly=True, samesite="lax",
            secure=settings.web_url.startswith("https"))
        return response

    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(PAGE)

    @app.get("/api/channels")
    async def channels(user_id: int = Depends(current_user)) -> list[dict]:
        return await repo.user_channels(user_id)

    @app.get("/api/channels/{channel_id}")
    async def report(
        channel_id: int, user_id: int = Depends(current_user)
    ) -> dict[str, Any]:
        if all(c["id"] != channel_id for c in await repo.user_channels(user_id)):
            raise HTTPException(404)
        return await repo.report(channel_id)

    return app
