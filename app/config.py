"""
Модуль конфигурации приложения.
Загружает настройки из переменных окружения
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Класс настроек приложения с валидацией через Pydantic."""

    # URL подключения к PostgreSQL бд
    database_url: str = "postgresql://postgres:1005@localhost:5432/deribit_prices"
    # URL API биржи Deribit
    deribit_base_url: str = "https://www.deribit.com/api/v2"

    class Config:
        # Путь к файлу с переменными окружения
        env_file = ".env"



settings = Settings()
