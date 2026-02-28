from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from app_config import settings
from utils.init_knowledge_base import init_knowledge_base

# 初始化数据库
init_db()
# 初始化知识库
init_knowledge_base()

# 创建FastAPI应用
app = FastAPI(
    title="Multi-Agent AI CRM API",
    description="基于LangGraph的多智能体CRM系统",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Multi-Agent AI CRM API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


# 导入路由
from api.routes import customers, agents, conversations

app.include_router(customers.router, prefix=f"{settings.API_V1_PREFIX}/customers", tags=["customers"])
app.include_router(agents.router, prefix=f"{settings.API_V1_PREFIX}/agents", tags=["agents"])
app.include_router(conversations.router, prefix=f"{settings.API_V1_PREFIX}/conversations", tags=["conversations"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
