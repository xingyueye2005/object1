from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from agent import user_router
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有源（开发环境可用，生产环境不推荐）
    allow_credentials=True,  # 允许携带 Cookie
    allow_methods=["*"],  # 允许所有 HTTP 方法（GET/POST/PUT/DELETE 等）
    allow_headers=["*"],  # 允许所有请求头
)
app.include_router(user_router)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app="main:app",  # 文件名改为你的实际文件名
        host="0.0.0.0",
        port=8002,
        reload=True
    )