from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI()

# Разрешаем сайту обращаться к серверу
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "expenses.db")


class ExpenseCreate(BaseModel):
    category: str
    amount: float


@app.on_event("startup")
def startup():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            amount REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.get("/")
def read_root():
    return {"message": "Привет, Нурис! Это мой первый веб-сервер."}


@app.get("/start")
def start():
    return {"message": "Трекер расходов запущен!"}


@app.get("/expenses")
def get_expenses():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, category, amount FROM expenses")
    rows = cursor.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "category": row[1],
            "amount": row[2]
        })
    return {"expenses": result}


@app.post("/expenses")
def create_expense(expense: ExpenseCreate):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (category, amount) VALUES (?, ?)",
        (expense.category, expense.amount)
    )
    conn.commit()
    conn.close()
    return {"message": "Расход успешно добавлен!"}


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()
    return {"message": f"Расход с ID {expense_id} удален"}


@app.get("/stats")
def get_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    rows = cursor.fetchall()
    by_category = {}
    for cat, total_cat in rows:
        by_category[cat] = total_cat

    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0]
    if total is None:
        total = 0

    conn.close()
    return {"total": total, "by_category": by_category}
