# Версия Питона
FROM python:3.11-slim

# Рабочая папка внутри контейнера
WORKDIR /app

# Устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код сервисав
COPY main.py .

# Объявляем том для хранения данных
VOLUME /app/data

# Порт
EXPOSE 80

# Команда для запуска
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]