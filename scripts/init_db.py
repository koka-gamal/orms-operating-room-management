import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

from app.db import Base
from app import models  # noqa: F401 - registers mapped tables
load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("Created missing ORMS tables.")
    print("No users were added. Create the first administrator with scripts/create_admin.py.")
