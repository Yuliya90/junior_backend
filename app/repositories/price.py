"""
Модуль репозитория для работы с данными о ценах.
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.price import Price


class PriceRepository:
    """Репозиторий для операций с таблицей prices"""

    def __init__(self, db: Session):
        """Инициализация репозитория с сессией бд."""
        self.db = db

    def create(self, ticker: str, price: float, timestamp: int) -> Price:
        """
        Создание новой записи цены в бд.

        Args:
            ticker: Тикер валютной пары (btc_usd, eth_usd)
            price: Цена в USD
            timestamp: UNIX timestamp момента получения цены

        Returns:
            Созданный объект Price
        """
        db_price = Price(ticker=ticker, price=price, timestamp=timestamp)
        self.db.add(db_price)
        self.db.commit()
        self.db.refresh(db_price)
        return db_price

    def get_all_by_ticker(self, ticker: str) -> list[Price]:
        """
        Получение всех цен для указанного тикера
        отсортированы по убыванию времени (новые первыми)
        """
        return (
            self.db.query(Price)
            .filter(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .all()
        )

    def get_latest_by_ticker(self, ticker: str) -> Price | None:
        """
        Получение последней цены для указанного тикера
        Возвращает None если данных нет.
        """
        return (
            self.db.query(Price)
            .filter(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .first()
        )

    def get_by_ticker_and_date_range(
        self, ticker: str, start_timestamp: int, end_timestamp: int
    ) -> list[Price]:
        """
        Получение цен за указанный период времени.

        Args:
            ticker: Тикер валютной пары
            start_timestamp: Начало периода (UNIX timestamp)
            end_timestamp: Конец периода (UNIX timestamp)

        Returns:
            Список цен по убыванию времени
        """
        return (
            self.db.query(Price)
            .filter(
                Price.ticker == ticker,
                Price.timestamp >= start_timestamp,
                Price.timestamp <= end_timestamp,
            )
            .order_by(desc(Price.timestamp))
            .all()
        )
