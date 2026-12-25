import getpass
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app import models  # noqa: F401 - registers mapped tables
from app.models import UserAccount
from app.security import hash_password

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)

email = input("Admin email: ").strip().lower()
full_name = input("Admin name: ").strip()
password = getpass.getpass("Admin password (12+ characters): ")
if len(password) < 12:
    raise SystemExit("Use at least 12 characters.")

with Session(engine) as db:
    existing = db.scalar(select(UserAccount).where(UserAccount.email == email))
    if existing:
        raise SystemExit("That email already exists.")
    db.add(UserAccount(email=email, full_name=full_name, role="admin", status="active", password_hash=hash_password(password)))
    db.commit()
print("Administrator account created.")
