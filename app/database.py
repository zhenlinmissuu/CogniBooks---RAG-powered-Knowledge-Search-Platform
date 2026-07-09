import os
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from elasticsearch import AsyncElasticsearch
from dotenv import load_dotenv
from google import genai

load_dotenv()

# postgres
POSTGRES_URL = os.getenv("DATABASE_URL") or ""
if POSTGRES_URL.startswith("postgresql://"):
    POSTGRES_URL = POSTGRES_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(POSTGRES_URL)
SessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def get_db():
    async with SessionLocal() as db:
        yield db
        
# elasticsearch
ELASTIC_URL = os.getenv("ELASTICSEARCH_URL")

es_client = AsyncElasticsearch(ELASTIC_URL)

async def get_es():
    try:
        yield es_client
    finally:
        pass

#gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def get_gemini() -> genai.Client:
    if not GEMINI_API_KEY or not GEMINI_API_KEY.strip():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GEMINI_API_KEY is not configured"
        )
    return genai.Client(api_key=GEMINI_API_KEY)
