from contextlib import asynccontextmanager
from api import tongzhi
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
from starlette.middleware.cors import CORSMiddleware

from sql_orm.user_class import engine, start_mq_consumer, stop_mq_consumer
from sql_orm.user_class import init_db
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
from sql_orm.massage import init_massagedb

# 定义 lifespan 上下文管理器
@asynccontextmanager
async def app_lifespan(app: FastAPI):
    """应用生命周期管理（核心）"""
    # 启动阶段
    print("🚀 应用启动中...")
    # 首次运行时取消注释，初始化数据库表
    await init_db()
    await init_massagedb()
    # await init_db()
    await start_mq_consumer()
    yield  # 应用运行阶段

    # 关闭阶段
    print("🛑 应用关闭中...")
    await stop_mq_consumer()
    await engine.dispose()
    print("✅ 数据库引擎已释放")

# 关键：将lifespan绑定到FastAPI实例
app = FastAPI(lifespan=app_lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有源（开发环境可用，生产环境不推荐）
    allow_credentials=True,  # 允许携带 Cookie
    allow_methods=["*"],  # 允许所有 HTTP 方法（GET/POST/PUT/DELETE 等）
    allow_headers=["*"],  # 允许所有请求头
)
app.include_router(tongzhi.user_router, tags=["通知管理"])


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

if __name__ == "__main__":
    import uvicorn
    # 开发环境建议：关闭reload；若需热重载，使用专业进程管理工具
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=False,
        log_level="info"
    )