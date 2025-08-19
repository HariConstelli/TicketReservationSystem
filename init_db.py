# init_db.py
from db import engine
from models import Book

Book.metadata.create_all(bind=engine)