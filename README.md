# DevOps Template — 4 контейнера

Шаблон сервиса для Junior DevOps: backend, БД, кэш и frontend в Docker.

## Сервисы

| Сервис       | Технология | Порт | Описание           
|--------------|------------|------|--------------------|
| **backend**  | Python FastAPI | 8000 | REST API           
| **db**       | PostgreSQL 16 | 5432 | База данных        
| **redis**    | Redis 7    | 6379 | Кэш                
| **frontend** | React (CRA) + Nginx | 3000 | SPA            

## Запуск

```bash
docker compose up --build
```

- Фронтенд: http://localhost:3000  
- Backend API: http://localhost:8000  
- Документация API (Swagger): http://localhost:8000/docs  

## API маршруты (backend)

- **GET `/`**: базовый ответ backend
- **GET `/health`**: health-check
- **GET `/db/status`**: проверка подключения к PostgreSQL
- **GET `/cache/test`**: проверка Redis-кэша (инкремент счётчика)
- **POST `/demo/write`**: запись в PostgreSQL + Redis
- **GET `/demo/read`**: чтение из PostgreSQL + Redis

### Примеры (Windows / PowerShell)

**Запись в БД и кэш:**

```powershell
curl -X POST http://localhost:8000/demo/write `
  -H "Content-Type: application/json" `
  -d "{\"service\":\"frontend\",\"message\":\"клик по кнопке\"}"
```

**Чтение из БД и кэша:**

```powershell
curl http://localhost:8000/demo/read
```

## Структура

```
├── docker-compose.yml    # Оркестрация 4 сервисов
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py       # FastAPI + Redis + PostgreSQL
│       └── database.py
├── db/
│   └── init.sql          # Инициализация PostgreSQL
└── frontend/
    ├── Dockerfile        # Multi-stage: Node build + Nginx
    ├── nginx.conf
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── App.js        # Проверка backend, DB, Redis
        ├── index.css
        └── index.js
```

## Локальная разработка (без Docker)

**Backend:**
```bash
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend && npm install && npm start
```

PostgreSQL и Redis должны быть запущены (например, через `docker compose up db redis -d`).
