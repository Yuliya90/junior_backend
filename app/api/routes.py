from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.repositories.price import PriceRepository
from app.schemas.price import PriceResponse, PriceLatestResponse

# Роутер с префиксом /prices для всех эндпоинтов цен
router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("", response_model=list[PriceResponse])
def get_all_prices(
    ticker: str = Query(..., description="Currency ticker (btc_usd or eth_usd)"),
    db: Session = Depends(get_db),
):
    """
    Получение истории цен для указанного тикера.
    Возвращает список записей, отсортированных по - новые первыми.
    """
    repository = PriceRepository(db)
    prices = repository.get_all_by_ticker(ticker)
    return prices


@router.get("/latest", response_model=PriceLatestResponse)
def get_latest_price(
    ticker: str = Query(..., description="Currency ticker (btc_usd or eth_usd)"),
    db: Session = Depends(get_db),
):
    """
    Получение актуальной цены для указанного тикера.
    error 404 если данных для тикера нет.
    """
    repository = PriceRepository(db)
    price = repository.get_latest_by_ticker(ticker)

    if not price:
        raise HTTPException(status_code=404, detail=f"No price found for ticker {ticker}")

    return price


@router.get("/filter", response_model=list[PriceResponse])
def get_prices_by_date(
    ticker: str = Query(..., description="Currency ticker (btc_usd or eth_usd)"),
    start_date: int = Query(..., description="Start date in UNIX timestamp"),
    end_date: int = Query(..., description="End date in UNIX timestamp"),
    db: Session = Depends(get_db),
):
    """
    Получение цен за указанный период времени.
    Фильтрует записи по UNIX timestamp начала и конца периода.
    """
    repository = PriceRepository(db)
    prices = repository.get_by_ticker_and_date_range(ticker, start_date, end_date)
    return prices
