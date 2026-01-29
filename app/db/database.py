"""
Модуль настройки подключения к бд.д
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# Создание SQLAlchemy для подключения к бд
engine = create_engine(settings.database_url)

# сессит для создания подключений к БД
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

#класс для всех моделей SQLAlchemy
Base = declarative_base()


def get_db():
    """
    Dependency для FastAPI - создает сессию БД для каждого запроса.
    Автоматически закрывает сессию после завершения.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
