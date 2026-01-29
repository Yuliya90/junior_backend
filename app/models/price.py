"""
Модуль с моделью Price для хранения цен.
"""

from sqlalchemy import Column, Integer, String, Float, BigInteger

from app.db.database import Base


class Price(Base):
    """
    Модель для хранения исторических данных о ценах.
    Каждая запись содержит тикер, цену и временную метку.
    """
    __tablename__ = "prices"

    # Уникальный идентификатор 
    id = Column(Integer, primary_key=True, index=True)
    # Тикер валютной пары (например, btc_usd, eth_usd)
    ticker = Column(String(20), nullable=False, index=True)
    # Цена в USD
    price = Column(Float, nullable=False)
    # Временная метка в формате UNIX timestamp
    timestamp = Column(BigInteger, nullable=False, index=True)
