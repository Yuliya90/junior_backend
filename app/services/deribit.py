"""
Модуль клиента для работы с API биржи Deribit.
"""

import httpx

from app.config import settings


class DeribitClient:
    """HTTP клиент для взаимодействия с API Deribit."""

    # Список тикеров
    TICKERS = ["btc_usd", "eth_usd"]

    def __init__(self):
        """Инициализация клиента с базовым URL."""
        self.base_url = settings.deribit_base_url

    def get_index_price(self, ticker: str) -> float:
        """
        Получение текущей индексной цены для указанного тикера.

        Args:
            ticker: Тикер валютной пары (btc_usd или eth_usd)

        Returns:
            Текущая индексная цена в USD

        """
        url = f"{self.base_url}/public/get_index_price"
        params = {"index_name": ticker}

        # HTTP запрос к API Deribit
        with httpx.Client() as client:
            response = client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        return data["result"]["index_price"]

    def get_all_prices(self) -> dict[str, float]:
        """
        Получение текущих цен

        Returns:
            Словарь {тикер: цена} для всех тикеров из TICKERS
        """
        prices = {}
        for ticker in self.TICKERS:
            prices[ticker] = self.get_index_price(ticker)
        return prices
