import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 应用日志级别：通过环境变量 LOG_LEVEL 设置（如 DEBUG / INFO / WARNING），默认 INFO
_log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, _log_level, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

from app.database import init_db
from app.seed import seed
from app.api import companies, keywords, opportunities, dashboard, reports, settings, data_sources, crawl
from app.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    try:
        seed()
    except Exception:
        pass
    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()


app = FastAPI(
    title="商机监控助手 API",
    description="绿色转型商机智能监控平台",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(companies.router, prefix="/api")
app.include_router(keywords.router, prefix="/api")
app.include_router(opportunities.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(settings.router, prefix="/api")
app.include_router(data_sources.router, prefix="/api")
app.include_router(crawl.router, prefix="/api")


@app.get("/")
def root():
    return {"service": "商机监控助手 API", "docs": "/docs"}
