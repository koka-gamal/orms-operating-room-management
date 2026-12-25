"""Shared FastAPI entry point; feature routes are grouped by the original members."""

import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .dependencies import APP_NAME, templates
from .member1_database_patients.routes import router as member1_router
from .member2_doctors_medical.routes import router as member2_router
from .member3_operating_rooms.routes import router as member3_router
from .member4_appointments_payments.routes import router as member4_router
from .member5_auth_admin.routes import router as member5_router

SECRET_KEY = os.getenv("SESSION_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SESSION_SECRET_KEY is missing. Set a private value in .env.")

app = FastAPI(title=APP_NAME)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax", https_only=False)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.exception_handler(HTTPException)
async def auth_error_page(request: Request, exc: HTTPException):
    if exc.status_code == 401:
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="member_5_admin/error.html",
        context={"app_name": APP_NAME, "status_code": exc.status_code, "message": exc.detail},
        status_code=exc.status_code,
    )


app.include_router(member1_router)
app.include_router(member2_router)
app.include_router(member3_router)
app.include_router(member4_router)
app.include_router(member5_router)
