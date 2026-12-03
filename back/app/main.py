from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from app.models.user import User
from app.models.lab import Lab
from app.models.reservation import Reservation
from app.models.equipment import Equipment
from app.database import Base, engine
from app.api import api_router
from app.common.exceptions import (
    BusinessException,
    business_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler,
)
from starlette.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import asyncio
from app.services import reservation_service, kb_service
from app.config import UPLOAD_DIR
from contextlib import asynccontextmanager

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 预热向量库：模型加载（约 15s）挪到启动阶段，避免拖慢首个请求、触发前端超时
    try:
        await asyncio.to_thread(kb_service.warmup)  # to_thread：别阻塞事件循环
    except Exception:
        logger.exception("向量库预热失败，服务继续启动")
    # 启动项目开启异步的扫描任务
    task = asyncio.create_task(reservation_service.run_expire_scan())
    yield
    task.cancel()  # 关闭项目同时取消异步任务


app = FastAPI(lifespan=lifespan)
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 挂载静态资源：/uploads/xxx.jpg → uploads/xxx.jpg
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 允许的前端源，不要直接写 ["*"]
    allow_credentials=True,  # ✅ 关键：允许前端携带 Authorization token
    allow_methods=["*"],  # 允许所有请求方法 GET POST PUT DELETE OPTIONS
    allow_headers=["*"],  # 允许所有请求头（包含Authorization）
)


@app.get("/")
def root():
    return {"message": "Hello FastAPI"}


# .venv\Scripts\Activate.ps1
# python.exe -m uvicorn app.main:app --reload --port 8000 --host 127.0.0.1
# pip install -r requirements.txt
# uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
