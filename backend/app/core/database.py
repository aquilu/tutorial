import logging
from sqlalchemy.orm import DeclarativeBase

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    pass


# Database is optional - the app works with in-memory game state.
# To enable persistence, install asyncpg and set DATABASE_URL.
_engine = None
_async_session = None


def _init_engine():
    global _engine, _async_session
    if _engine is not None:
        return

    try:
        from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
        from app.core.config import settings
        _engine = create_async_engine(settings.database_url, echo=False)
        _async_session = async_sessionmaker(_engine, class_=AsyncSession, expire_on_commit=False)
    except Exception as e:
        logger.warning(f"Database not available: {e}. Running in memory-only mode.")


async def get_db():
    _init_engine()
    if _async_session is None:
        yield None
        return
    async with _async_session() as session:
        yield session


async def init_db():
    _init_engine()
    if _engine is None:
        return
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
