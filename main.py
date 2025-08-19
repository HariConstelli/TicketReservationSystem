# main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db import SessionLocal
from models import Book as BookModel

# init_db.py
from db import engine
from models import Book

Book.metadata.create_all(bind=engine)

app = FastAPI()

class BookSchema(BaseModel):
    title: str
    author: str
    publisher: str

class BookResponse(BookSchema):
    id: int
    class Config:
        orm_mode = True

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/books")
def create_book(book: BookSchema, db: Session = Depends(get_db)):
    db_book = BookModel(**book.dict())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

# 🔵 Read All
@app.get("/books", response_model=list[BookResponse])
def read_books(db: Session = Depends(get_db)):
    return db.query(BookModel).all()

# 🔵 Read One
@app.get("/books/{id}", response_model=BookResponse)
def read_book(id: int, db: Session = Depends(get_db)):
    book = db.query(BookModel).get(id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

# 🟠 Update
@app.put("/books/{id}", response_model=BookResponse)
def update_book(id: int, book: BookSchema, db: Session = Depends(get_db)):
    db_book = db.query(BookModel).get(id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    for key, value in book.dict().items():
        setattr(db_book, key, value)
    db.commit()
    db.refresh(db_book)
    return db_book

# 🔴 Delete
@app.delete("/books/{id}")
def delete_book(id: int, db: Session = Depends(get_db)):
    db_book = db.query(BookModel).get(id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted successfully",
            'data': db_book,
            'status code': 200}
