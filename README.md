# Deribit Price Tracker

Сервис для отслеживания цен BTC и ETH с биржи Deribit.

## Требования

- Python 3.11+
- PostgreSQL

## Установка

1. Создайте виртуальное окружение и активируйте его:

```bash
python -m venv venv

venv\Scripts\activate     # Windows
source venv/bin/activate  # Linux/Mac
```

2. Установите зависимости:

```bash
pip install -r requirements.txt
```

3. Создайте базу данных PostgreSQL:

```sql
CREATE DATABASE deribit_prices;
```

4.  После создания БД проверьте, что в app/config.py правильный пароль:

```
database_url: str = "postgresql://postgres:ВАШ_ПАРОЛЬ@localhost:5432/deribit_prices"
```

## Запуск

```bash
py -m uvicorn app.main:app --reload
```

API: http://localhost:8000

Документация: http://localhost:8000/docs

При запуске автоматически стартует планировщик, который каждую минуту получает цены с Deribit и сохраняет в БД.

## API Endpoints

### Получить все цены по тикеру

```
GET /prices?ticker=btc_usd
```

### Получить последнюю цену

```
GET /prices/latest?ticker=btc_usd
```

### Получить цены с фильтром по дате

```
GET /prices/filter?ticker=btc_usd&start_date=1700000000&end_date=1700100000
```

Параметры `start_date` и `end_date` - UNIX timestamp.

## Design Decisions

### Архитектура


- **models/** - SQLAlchemy модели (слой данных)
        
        class Price(Base):
        ┌───────────┬─────────────┬────────────────────────────────────────────────┐
        │  Колонка  │     Тип     │                     Описание                      │
        ├───────────┼─────────────┼────────────────────────────────────────────────┤
        │ id        │ Integer, PK │ Уникальный идентификатор записи │
        ├───────────┼─────────────┼────────────────────────────────────────────────┤
        │ ticker    │ String(20)  │ Имя валютной пары (btc_usd / eth_usd)     │
        ├───────────┼─────────────┼────────────────────────────────────────────────┤
        │ price     │ Float       │ Цена на момент запроса                         │
        ├───────────┼─────────────┼────────────────────────────────────────────────┤
        │ timestamp │ BigInteger  │ UNIX-время            │
        └───────────┴─────────────┴────────────────────────────────────────────────┘
        index=True на ticker и timestamp — создаёт индексы в БД, и фильтрация по этим полям работает быстрее.

        BigInteger вместо DateTime — UNIX timestamp не зависит от часовых поясов и быстрее.

- **schemas/** - Pydantic схемы для валидации и сериализации

        - Model (Price) — описывает, как данные лежат в базе
        - Schema (PriceResponse) — описывает, как данные выглядят в ответе API

        from_attributes = True, значит данные придут не как словарь, а как объект SQLAlchemy с атрибутами (.id, .ticker....). 

        PriceLatestResponse — то же самое, но без id, т.к для последней цены id не нужен клиенту.

- **repositories/** - паттерн Repository для работы с БД

        Repository Pattern — работа с базой

        - create() — создаёт запись. add() добавляет в сессию, commit() записывает в БД, refresh() подтягивает сгенерированный id.
        - get_all_by_ticker() — все цены по тикеру, отсортированы по убыванию времени (новые сверху).
        - get_latest_by_ticker() — .first()  — возвращает одну свежую запись.
        - get_by_ticker_and_date_range() — фильтрация по диапазону UNIX timestamp.

- **services/** - бизнес-логика и внешние интеграции

        - get_index_price() — отправляет GET-запрос к  API Deribit: https://www.deribit.com/api/v2/public/get_index_price?index_name=btc_usd. Получает JSON, достаёт число из result.index_price.
        - httpx.Client() — используется чтобы соединение корректно закрылось.
        - raise_for_status() — выдает исключение, если сервер вернул ошибку
        - get_all_prices() — проходит по обоим тикерам и возвращает словарь {"btc_usd": 97000.5, "eth_usd": 3200.1}.

- **api/** - HTTP эндпоинты

        - APIRouter(prefix="/prices") — все эндпоинты в этом файле будут начинаться с /prices.
        - Query(...) — троеточие означает, что параметр обязательный. Без ticker запрос вернёт 422  error
        - Depends(get_db) — FastAPI вызывает get_db(), получает сессию, передаёт в db. После ответа —  закрывает скссию (блок finally).
        - response_model=list[PriceResponse] — FastAPI автоматически конвертирует список ORM-объектов в JSON через Pydantic-схему.

        Эндпоиинты:
        - GET /prices?ticker=btc_usd — все цены по тикеру
        - GET /prices/latest?ticker=btc_usd — последняя цена
        - GET /prices/filter?ticker=...&start_date=...&end_date=... — цены в диапазоне дат

- **main.py** - главный файл

  - Base.metadata.create_all(bind=engine) — при запуске проверяет, существуют ли таблицы в БД. Если нет — создаёт их по описанию из моделей.
  - lifespan — цикл:
    - До yield — код выполняется при старте
    - После yield — код выполняется при остановке
  - fetch_and_save_prices() — функция, которую планировщик вызывает каждую минуту. Она сама создаёт сессию БД, забирает цены из Deribit и сохраняет через репозиторий.
  - app.include_router(prices_router) — подключает все эндпоинты из routes.py        


