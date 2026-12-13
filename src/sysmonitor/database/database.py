
import os
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker


def get_default_database_path() -> Path:
    """Возвращает стандартный путь к базе данных SysMonitor"""

    if os.name == "nt":
        base_path = Path(
            os.getenv(
                "LOCALAPPDATA",
                str(Path.home() / "AppData" / "Local"),
            )
        )
    else:
        base_path = Path(
            os.getenv(
                "XDG_DATA_HOME",
                str(Path.home() / ".local" / "share"),
            )
        )

    return base_path / "SysMonitor" / "sysmonitor.db"


@dataclass
class Database:
    """Управляет подключением к SQLite и сессиями SQLAlchemy"""

    engine: Engine
    session_factory: sessionmaker[Session]

    def initialize(self) -> None:
        """Создаёт таблицы, описанные в ORM-моделях."""

        from sysmonitor.database.models import Base

        Base.metadata.create_all(self.engine)

    def close(self) -> None:
        """Освобождает ресурсы подключения."""

        self.engine.dispose()


def create_database(
    database_url: str | URL | None = None,
) -> Database:
    """Создаёт объект базы данных"""

    if database_url is None:
        database_path = get_default_database_path()
        database_path.parent.mkdir(parents=True, exist_ok=True)

        database_url = URL.create(
            "sqlite+pysqlite",
            database=str(database_path),
        )

    engine = create_engine(
        database_url,
        connect_args={"timeout": 10},
    )

    session_factory = sessionmaker(
        bind=engine,
        class_=Session,
        expire_on_commit=False,
    )

    return Database(
        engine=engine,
        session_factory=session_factory,
    )
