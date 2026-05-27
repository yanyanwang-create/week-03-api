from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
app = FastAPI(title="Book Tracker API", version="1.0.0")

class BookCreate(BaseModel):
    title: str
    author: str
    status: str = "want_to_read"
    rating: Optional[int] = None

class BookUpdate(BaseModel):
    status: Optional[str] = None
    rating: Optional[int] = None

books_db = []
next_id = 1
@app.get("/")
def read_root():
    return {"message": "Welcome to Book Tracker API"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/books")
def get_books(status: Optional[str] = None):
    if status:
        return [b for b in books_db if b["status"] == status]
    return books_db

@app.get("/books/stats")
def get_stats():
    total = len(books_db)
    reading = len([b for b in books_db if b["status"] == "reading"])
    read = len([b for b in books_db if b["status"] == "read"])
    want_to_read = len([b for b in books_db if b["status"] == "want_to_read"])

    rated_books = [b for b in books_db if b["rating"] is not None]
    average_rating = 0
    if rated_books:
        average_rating = sum(b["rating"] for b in rated_books) / len(rated_books)

    return {
        "total": total,
        "reading": reading,
        "read": read,
        "want_to_read": want_to_read,
        "average_rating": average_rating
    }
@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books_db:
        if book["id"] == book_id:
            return book
    return {"error": "Book not found"}

@app.post("/books")
def create_book(book: BookCreate):
    global next_id

    new_book = {
        "id": next_id,
        "title": book.title,
        "author": book.author,
        "status": book.status,
        "rating": book.rating
    }

    books_db.append(new_book)
    next_id += 1

    return new_book

@app.put("/books/{book_id}")
def update_book(book_id: int, updated_book: BookUpdate):
    for book in books_db:
        if book["id"] == book_id:

            if updated_book.status is not None:
                book["status"] = updated_book.status

            if updated_book.rating is not None:
                book["rating"] = updated_book.rating

            return book

    return {"error": "Book not found"}

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    global books_db

    books_db = [b for b in books_db if b["id"] != book_id]

    return {"message": "Book deleted"}