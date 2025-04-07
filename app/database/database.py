from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession
from sqlalchemy.orm import sessionmaker
from .model import Base
DATABASE_URL = 'mysql+aiomysql://root:Aashutosh%40123@localhost/sword'


engine = create_async_engine(DATABASE_URL,echo=True)

Session_Local = sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)

async def get_DB():
    async with Session_Local() as session:
        yield session

async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all) 
