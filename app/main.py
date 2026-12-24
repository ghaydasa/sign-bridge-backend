"""Application factory."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from app.api.routes import (conversations, dictionary, emergency, health, languages, lessons,
                            practice, progress, recognition, speech, translation)
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.core.seed import seed
from app.utils.errors import AppError


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    yield


def failure(status_code: int, code: str, message: str, details=None) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={
        "success": False, "status": code, "mode": get_settings().app_mode, "data": None,
        "error": {"code": code, "message": message, "details": details}})


app = FastAPI(title="Sign Bridge API", version="0.1.0", lifespan=lifespan)


@app.middleware("http")
async def limit_body(request: Request, call_next):
    """Early rejection by declared size. Also set a body limit on the production proxy."""
    size = request.headers.get("content-length", "0")
    if size.isdigit() and int(size) > (get_settings().max_upload_mb + 1) * 1024 * 1024:
        return failure(413, "file_too_large", "Request body is too large")
    return await call_next(request)


# Added last so CORS headers are present on every response, including errors.
app.add_middleware(CORSMiddleware, allow_origins=get_settings().origins,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type", "X-User-Id"])


@app.exception_handler(AppError)
def app_error(_: Request, exc: AppError):
    return failure(exc.status_code, exc.code, exc.message)


@app.exception_handler(RequestValidationError)
def invalid(_: Request, exc: RequestValidationError):
    details = [{"field": ".".join(map(str, e["loc"])), "message": e["msg"]} for e in exc.errors()]
    return failure(422, "validation_error", "Invalid request", details)


@app.exception_handler(HTTPException)
def http_error(_: Request, exc: HTTPException):
    return failure(exc.status_code, "http_error", str(exc.detail))


for module in (health, languages, recognition, translation, speech, dictionary,
               lessons, practice, progress, conversations, emergency):
    app.include_router(module.router, prefix="/api/v1")


@app.get("/", include_in_schema=False)
def web_app() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


app.mount("/refs", StaticFiles(directory=Path(__file__).parent / "static" / "refs"), name="refs")
