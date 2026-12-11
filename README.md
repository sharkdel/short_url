# Два микросервиса на базе FastAPI

Два микросервиса на базе FastAPI с хранением данных в SQLite и упаковкой в Docker с использованием именованных томов.

## Структура проекта
- `ToDo-service/` — реализует CRUD-операции для списка задач с хранением данных в SQLite.
- `url_shortener/` — создаёт короткие ссылки для длинных URL, перенаправляет по короткому идентификатору и предоставляет информацию о ссылке с хранением данных в SQLite.

## Локальный запуск (без Docker)

### 1. ToDo-сервис
```bash
cd ToDo-service
pip install -r requirements.txt
uvicorn main:app --port 8000 --reload
```
Документация Swagger: `http://127.0.0`

### 2. Сервис сокращения ссылок
```bash
cd url_shortener
pip install -r requirements.txt
uvicorn main:app --port 8001 --reload
```
Документация Swagger: `http://127.0.0`

## Запуск через Docker

### 1. Создание именованных томов
```bash
docker volume create todo_data
docker volume create shorturl_data
```

### 2. Запуск готовых образов из Docker Hub
```bash
docker run -d -p 8000:80 -v todo_data:/app/data savelena2012/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data savelena2012/shorturl-service:latest
```

### 3. Документация Swagger доступна по адресам
```bash
ToDo-сервис: `http://localhost:8000/docs`
Сервис сокращения ссылок: `http://localhost:8001/docs`
```