import os
import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Text, DateTime, JSON

# Parse Supabase connection string for asyncpg
raw_uri = os.getenv("SUPABASE_URI", "postgresql://postgres:gowindbm48%40.@db.zftnnweyrugcreahazsl.supabase.co:5432/postgres")
# asyncpg requires the scheme to be postgresql+asyncpg
async_uri = raw_uri.replace("postgresql://", "postgresql+asyncpg://")

engine = create_async_engine(
    async_uri, 
    echo=False, 
    pool_pre_ping=True,
    # Supabase sometimes requires SSL config, but asyncpg usually handles it.
)

async_session = async_sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    google_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    email: Mapped[str] = mapped_column(String, nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

class QueryRecord(Base):
    __tablename__ = "queries"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String, index=True)
    question: Mapped[str] = mapped_column(Text)
    html_solution: Mapped[str] = mapped_column(Text)
    video_path: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

class LLMCache(Base):
    __tablename__ = "llm_cache"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    prompt_hash: Mapped[str] = mapped_column(String, unique=True, index=True)
    response: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
