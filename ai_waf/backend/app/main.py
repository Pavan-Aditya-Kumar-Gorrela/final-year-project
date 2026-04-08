import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from .core.config import settings
from .db.session import engine, AsyncSessionLocal
from .models.base import Base
from .models.domain import User, SystemSetting
from .core.security import get_password_hash
from .api.router import api_router
from .agent.middleware import WAFProxyMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create default admin user if not exists
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.username == "admin"))
        user = result.scalars().first()
        if not user:
            admin_user = User(
                username="admin",
                hashed_password=get_password_hash("admin123"),
                is_superuser=True
            )
            db.add(admin_user)
        
        # Initialize default target_url if not exists
        result = await db.execute(select(SystemSetting).where(SystemSetting.key == "target_url"))
        setting = result.scalars().first()
        if not setting:
            db.add(SystemSetting(key="target_url", value=settings.TARGET_SERVER_URL))
            
        await db.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("Database initialized.")
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.add_middleware(WAFProxyMiddleware)
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "AI WAF is running"}
