from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession
from sqlalchemy.orm import sessionmaker
from .model import Base
import os
from urllib.parse import quote_plus

# Get database URL from environment variable
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    'mysql+aiomysql://root:Aashutosh%40123@localhost/sword'  # fallback for local development
)

# For production, ensure proper URL encoding
if DATABASE_URL and not DATABASE_URL.startswith('mysql+aiomysql://'):
    # If DATABASE_URL is provided by Render/other services in a different format, convert it
    DATABASE_URL = DATABASE_URL.replace('mysql://', 'mysql+aiomysql://')

engine = create_async_engine(DATABASE_URL, echo=False)  # Set echo=False for production

Session_Local = sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)

async def get_DB():
    async with Session_Local() as session:
        yield session

async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all) 
