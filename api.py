from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from pydantic import BaseModel

app = FastAPI()

# --- 1. РАЗРЕШАЕМ САЙТУ ОБЩАТЬСЯ С СЕРВЕРОМ (CORS) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. МОДЕЛЬ ДЛЯ ДОБАВЛЕНИЯ РАСХОДА ---
class ExpenseCreate(BaseModel):
    category: str
    amount: float

# --- 3. ГЛАВНАЯ СТРАНИЦА ---
@app.get("/")
def read_root():
    return {"message": "Привет, Нурис! Это мой первый веб-сервер."}

# --- 4. ПОЛУЧИТЬ ВСЕ РАСХОДЫ (GET) ---
@app.get("/expenses")
def get_expenses():
    conn = sqlite3.connect("expenses.db")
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

# --- 5. ДОБАВИТЬ РАСХОД (POST) ---
@app.post("/expenses")
def create_expense(expense: ExpenseCreate):
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    
    # ВОТ ЗДЕСЬ БЫЛА ОШИБКА. Теперь мы просто вставляем данные в базу.
    cursor.execute(
        "INSERT INTO expenses (category, amount) VALUES (?, ?)", 
        (expense.category, expense.amount)
    )
    conn.commit()
    conn.close()
    
    return {"message": "Расход успешно добавлен!"}

# --- 6. УДАЛИТЬ РАСХОД (DELETE) ---
@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()
    return {"message": f"Расход с ID {expense_id} удален"}

@app.get("/stats")
def get_stats():
    conn = sqlite3.connect("expenses.db")
    cursor = conn.cursor()

    cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    rows = cursor.fetchall()
    by_category = {}
    for cat, total_cat in rows:
        by_category[cat] = total_cat

    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0]
    if total is None:
        if total is None:
            total = 0

    conn.close()
    return {"total": total, "by_category": by_category}