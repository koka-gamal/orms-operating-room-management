import os
from datetime import datetime

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.templating import Jinja2Templates

from .db import get_db
from .models import Doctor, UserAccount

APP_NAME = os.getenv("APP_NAME", "ORMS | Operating Room Management")
templates = Jinja2Templates(directory="app/templates")
STAFF_ROLES = ("admin", "doctor", "nurse", "staff")
ADMIN_ROLES = ("admin",)


def require_user(request: Request, db: Session = Depends(get_db)) -> UserAccount:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Sign in required")
    user = db.get(UserAccount, user_id)
    if not user or user.status != "active":
        request.session.clear()
        raise HTTPException(status_code=401, detail="Account is unavailable")
    return user


def require_roles(*roles: str):
    def dependency(user: UserAccount = Depends(require_user)) -> UserAccount:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="You do not have permission to open this page")
        return user

    return dependency


def page(request: Request, template: str, user: UserAccount, **context):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"app_name": APP_NAME, "current_user": user, **context},
    )


def local_datetime(value: str) -> datetime:
    # MySQL DATETIME has no timezone. Treat browser-entered values as configured local time.
    return datetime.fromisoformat(value)


def own_doctor_id(db: Session, user: UserAccount) -> int | None:
    return db.scalar(select(Doctor.doctor_id).where(Doctor.user_id == user.user_id))
