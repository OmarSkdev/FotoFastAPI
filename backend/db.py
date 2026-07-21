from collections.abc import AsyncGenerator
from datetime import datetime
import uuid

from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, relationship

BASEDATOS_URL = "postgresql+asyncpg://postgres:admin@localhost:5432/socialmedia"

class Base(DeclarativeBase):
    pass

class Posteo(Base):
    __tablename__ = "posteos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pieFoto = Column(Text)
    url = Column(String, nullable=False)
    tipo_archivo = Column(String, nullable=False)
    nombre_archivo = Column(String, nullable=False)
    creado_en = Column(DateTime, default=datetime.utcnow)

engine = create_async_engine(BASEDATOS_URL, echo=True)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session