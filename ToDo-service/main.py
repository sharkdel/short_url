from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import os
import sqlite3

app = FastAPI(title="ToDo service with sqlite")

# Модель для POST запроса
class CreateItem(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

# Формат ответа во всех эндпойнтах
class TodoItem(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool

# # Модель для PUT запроса
class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

# Подключение к SQLite
os.makedirs("data", exist_ok=True)
conn = sqlite3.connect("data/todo.db", check_same_thread=False)
cur = conn.cursor()

# Создаем таблицу, если её нет, называем todo
cur.execute("""
CREATE TABLE IF NOT EXISTS todo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    completed INTEGER DEFAULT 0
)
""")
conn.commit()


# POST создание задачи (title, description?, completed=false)
@app.post("/items", response_model=TodoItem, status_code=status.HTTP_201_CREATED)
def create_item(item: CreateItem):
    # Вставляем данные в таблицу
    cur.execute(
        "INSERT INTO todo (title, description, completed) VALUES (?, ?, ?)",
        (item.title, item.description, item.completed)
    )
    conn.commit() # сохраняем изменения
    # Получаем id только что добавленной строки
    new_id = cur.lastrowid

    return {
        "id": new_id,
        "title": item.title,
        "description": item.description,
        "completed": item.completed
    }

# GET /items: получение списка всех задач.
@app.get("/items", response_model=list[TodoItem])
def get_items():
    # Выбираем все задачи из таблицы 
    cur.execute("SELECT id, title, description, completed FROM todo")
    rows = cur.fetchall()

    # Преобразуем каждую строку в json-словарь для ответа
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "completed": bool(row[3])
        })
    return result

# GET /items/{item_id}: получение задачи по ID.
@app.get("/items/{item_id}", response_model=TodoItem)
def get_item(item_id: int):
    cur.execute("SELECT id, title, description, completed FROM todo WHERE id = ?", (item_id,))
    row = cur.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")
    
    return TodoItem(
        id=row[0],
        title=row[1],
        description=row[2],
        completed=bool(row[3])
    )

# PUT /items/{item_id}: обновление задачи по ID.
@app.put("/items/{item_id}", response_model=TodoItem)
def update_item(item_id: int, item: TodoUpdate):
    cur.execute("SELECT id, title, description, completed FROM todo WHERE id = ?", (item_id,))
    row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")

    new_title = item.title if item.title is not None else row[1]
    new_description = item.description if item.description is not None else row[2]
    new_completed = item.completed if item.completed is not None else bool(row[3])

    cur.execute(
        "UPDATE todo SET title = ?, description = ?, completed = ? WHERE id = ?",
        (new_title, new_description, int(new_completed), item_id)
    )
    conn.commit()

    return TodoItem(
        id=item_id,
        title=new_title,
        description=new_description,
        completed=new_completed
    )

# DELETE /items/{item_id}: удаление задачи.
@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    cur.execute("SELECT id FROM todo WHERE id = ?", (item_id,))
    if cur.fetchone() is None:
        raise HTTPException(status_code=404, detail="item not found")
    cur.execute("DELETE FROM todo WHERE id = ?", (item_id,))
    conn.commit()   
    return None