"""Apply the versioned MySQL schema files and synthetic demo seed."""

from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine

from app.db import DATABASE_URL

ROOT = Path(__file__).resolve().parents[1]
SQL_FILES = [
    ROOT / "database" / "01_core_and_rooms.sql",
    ROOT / "database" / "02_operations_and_scheduling.sql",
    ROOT / "database" / "03_clinical_workflows.sql",
    ROOT / "database" / "04_payments_and_reporting.sql",
    ROOT / "database" / "seeds" / "seed_demo.sql",
]


def split_statements(source: str) -> list[str]:
    """Split the project's simple SQL scripts on semicolons outside strings/comments."""
    result: list[str] = []
    current: list[str] = []
    quote: str | None = None
    i = 0
    while i < len(source):
        char = source[i]
        next_char = source[i + 1] if i + 1 < len(source) else ""
        if quote:
            current.append(char)
            if char == "\\" and i + 1 < len(source):
                i += 1
                current.append(source[i])
            elif char == quote:
                if i + 1 < len(source) and source[i + 1] == quote:
                    i += 1
                    current.append(source[i])
                else:
                    quote = None
        elif char in ("'", '"', "`"):
            quote = char
            current.append(char)
        elif char == "#" or (char == "-" and next_char == "-"):
            while i < len(source) and source[i] not in "\r\n":
                i += 1
            current.append("\n")
        elif char == "/" and next_char == "*":
            i += 2
            while i + 1 < len(source) and source[i : i + 2] != "*/":
                i += 1
            i += 1
            current.append(" ")
        elif char == ";":
            statement = "".join(current).strip()
            if statement:
                result.append(statement)
            current = []
        else:
            current.append(char)
        i += 1
    trailing = "".join(current).strip()
    if trailing:
        result.append(trailing)
    return result


def main() -> None:
    load_dotenv()
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    with engine.connect() as connection:
        for sql_file in SQL_FILES:
            print(f"Applying {sql_file.relative_to(ROOT)}")
            for statement in split_statements(sql_file.read_text(encoding="utf-8-sig")):
                connection.exec_driver_sql(statement)
            connection.commit()
    engine.dispose()
    print("Database schema and synthetic demo seed are ready.")


if __name__ == "__main__":
    main()
