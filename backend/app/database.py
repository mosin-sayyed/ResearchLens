import os 
from sqlalchemy import create_engine

from sqlalchemy.orm import sessionmaker, declarative_base

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL= os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE is not set in .env")


engine=create_engine(DATABASE_URL)

session_local=sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base=declarative_base()

def get_db():
    db=session_local()
    try:
        yield db

    finally:
        db.close()    