import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler

from app.api.routes import router as prices_router
from app.db.database import engine, Base, SessionLocal
from app.services.deribit import DeribitClient
from app.repositories.price import PriceRepository

# Создание таблиц в бд при запуске приложения
Base.metadata.create_all(bind=engine)

# Инициализация планировщика фоновых задач
scheduler = BackgroundScheduler()


def fetch_and_save_prices():
    """
    Функция получения текущих цен с Deribit и сохранение их в бд
    Вызывается планировщиком каждую минуту
    """
    client = DeribitClient()
    db = SessionLocal()

    try:
        repository = PriceRepository(db)
        # Получение цен для всех тикеров (BTC и ETH)
        prices = client.get_all_prices()
        # Текущая временная метка в формате UNIX timestamp
        timestamp = int(time.time())

        # Сохранение цены в бд
        for ticker, price in prices.items():
            repository.create(ticker=ticker, price=price, timestamp=timestamp)

        print(f"Prices saved: {prices} at {timestamp}")
    except Exception as e:
        print(f"Error fetching prices: {e}")
    finally:
        # Закрытие сессии бд
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Контекстный менеджер жизненного цикла приложения.
    Запускает планировщик при старте и останавливает при завершении.
    """
    # Добавление задачи на получение цен каждую минуту
    scheduler.add_job(fetch_and_save_prices, "interval", minutes=1)
    scheduler.start()
    print("Scheduler started - fetching prices every minute")
    yield
    # Остановка планировщика при завершении приложения
    scheduler.shutdown()
    print("Scheduler stopped")


# Инициализация FastAPI приложения с метаданными
app = FastAPI(
    title="Deribit Price Tracker",
    description="API for tracking BTC and ETH prices from Deribit",
    version="1.0.0",
    lifespan=lifespan,
)

# Подключение роутера с эндпоинтами для работы с ценами
app.include_router(prices_router)


@app.get("/health")
def health_check():
    """Эндпоинт для проверки работоспособности сервиса."""
    return {"status": "ok"}
