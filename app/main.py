"""Prepared FastAPI shell; branding and student feature routers grow by lesson."""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.concurrency import run_in_threadpool
from starlette.middleware.gzip import GZipMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import branding, database, security, portfolio_bot
from app.features import accounts, roles, availability, lab
from app.settings import Settings
from studio_tools.live import revision as current_revision

APP_ROOT = Path(__file__).resolve().parent


def _browser_headers(response, request):
    """Apply browser restrictions to all portfolio responses."""
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=(), payment=()"
    )
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    if request.url.path.startswith(
        ("/api/", "/admin", "/dashboard", "/login", "/signup")
    ):
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "img-src 'self'; connect-src 'self'; base-uri 'none'; "
        "frame-ancestors 'none'; form-action 'self'; object-src 'none'"
    )


def create_app(settings=None):
    """Create an isolated testable app; no test uses the learner's real database."""
    settings = settings or Settings.load()
    database.initialize(settings)
    hosted = settings.mode == "production"
    application = FastAPI(
        openapi_url=None if hosted else "/openapi.json",
        title="IS373 App Studio",
        docs_url=None,
        redoc_url=None,
    )
    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[urlsplit(settings.origin).hostname],
        www_redirect=False,
    )
    application.state.settings = settings
    application.state.current_user = security.authenticate
    application.state.brand = branding.load_brand
    application.state.portfolio = branding.load_portfolio
    application.state.templates = Jinja2Templates(directory=APP_ROOT / "templates")
    application.state.live_reload = (
        settings.mode == "development" and os.getenv("STUDIO_LIVE_RELOAD", "1") == "1"
    )
    application.include_router(accounts.router)
    for router in (roles.router, availability.router, lab.router):
        application.include_router(router)
    application.state.feature_flags = lambda: {
        "accounts": any(route.path == "/api/me" for route in accounts.router.routes),
        "roles": any(route.path == "/api/admin" for route in roles.router.routes),
    }
    application.mount(
        "/static",
        GZipMiddleware(
            StaticFiles(directory=APP_ROOT / "static"),
            minimum_size=1000,
            compresslevel=4,
        ),
        name="static",
    )

    @application.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, error: RequestValidationError):
        # FastAPI's default error can echo rejected input, including passwords.
        details = [
            {key: item[key] for key in ("loc", "msg", "type")}
            for item in error.errors()
        ]
        return JSONResponse({"detail": details}, status_code=422)

    @application.middleware("http")
    async def response_protections(request, call_next):
        if hosted and request.url.path.rstrip("/") in {
            "/docs",
            "/__studio/revision",
            "/signup",
            "/api/signup",
        }:
            response = JSONResponse({"detail": "Not found"}, status_code=404)
        else:
            response = await call_next(request)
        _browser_headers(response, request)
        if request.url.path.startswith("/static/") and response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=3600"
        else:
            response.headers["Cache-Control"] = "no-store"
        if settings.mode == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        return response

    @application.post("/api/portfolio-question", include_in_schema=False)
    async def portfolio_question(request: Request):
        origin = request.headers.get("origin")
        if (hosted or origin) and origin != settings.origin.rstrip("/"):
            return JSONResponse(
                {"message": "Use the form on this site."}, status_code=403
            )
        if (
            request.headers.get("content-type", "").partition(";")[0].strip().lower()
            != "application/json"
        ):
            return JSONResponse({"message": "Use JSON."}, status_code=415)
        await run_in_threadpool(security.limit_questions, request)
        try:
            body = bytearray()
            async for chunk in request.stream():
                if len(body) + len(chunk) > 4096:
                    return JSONResponse(
                        {"message": "Question too large."}, status_code=413
                    )
                body.extend(chunk)
            payload = json.loads(body)
            if not isinstance(payload, dict) or set(payload) != {"question"}:
                raise ValueError()
            result = await run_in_threadpool(portfolio_bot.ask, payload["question"])
        except (ValueError, TypeError, RecursionError):
            return JSONResponse(
                {"message": "Enter a question of at most 500 characters."},
                status_code=400,
            )
        visible = ("status", "message", "answer", "retrieved_chunks")
        return JSONResponse({key: result[key] for key in visible if key in result})

    @application.get("/", include_in_schema=False)
    def home(request: Request):
        return application.state.templates.TemplateResponse(
            request=request, name="home.html", context={}
        )

    @application.get("/docs", include_in_schema=False)
    def api_map(request: Request):
        return application.state.templates.TemplateResponse(
            request=request, name="api.html", context={}
        )

    @application.get("/projects", include_in_schema=False)
    def projects(request: Request):
        return application.state.templates.TemplateResponse(
            request=request, name="projects.html", context={}
        )

    @application.get("/projects/{slug}", include_in_schema=False)
    def project_article(request: Request, slug: str):
        articles = {
            "vibeshift": "project_vibeshift.html",
            "safety-locator": "project_safety_locator.html",
            "task-manager": "project_task_manager.html",
            "portfolio": "project_portfolio.html",
            "operations": "project_operations.html",
            "sql-assistant": "project_sql.html",
            "northline": "project_northline.html",
            "lecture-to-learning": "project_group.html",
        }
        if slug not in articles:
            return JSONResponse({"detail": "Not found"}, status_code=404)
        return application.state.templates.TemplateResponse(
            request=request, name=articles[slug], context={}
        )

    @application.get("/health")
    def health():
        return {"status": "ok", "mode": settings.mode}

    @application.get("/brand.css", include_in_schema=False)
    def brand_css():
        return Response(branding.stylesheet(), media_type="text/css")

    @application.get("/__studio/revision", include_in_schema=False)
    def revision():
        if not application.state.live_reload:
            return JSONResponse({"detail": "Not found"}, status_code=404)

        return {"revision": current_revision()}

    return application
