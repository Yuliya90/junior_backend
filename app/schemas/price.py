"""
Модуль Pydantic схем для сериализации данных о ценах.
Определяет структуру ответов API.
"""

from pydantic import BaseModel


class PriceResponse(BaseModel):
    """Схема ответа с информацией о цене"""
    id: int           # Уникальный id записи
    ticker: str       # Тикер валютной пары
    price: float      # Цена в USD
    timestamp: int    # UNIX timestamp

    class Config:
        from_attributes = True


class PriceLatestResponse(BaseModel):
    """Схема ответа для последней цены"""
    ticker: str       # Тикер валютной пары
    price: float      # Цена в USD
    timestamp: int    # UNIX timestamp

    class Config:
        from_attributes = True
