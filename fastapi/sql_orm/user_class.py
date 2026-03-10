import asyncio
import json
import uuid
import traceback
from contextlib import asynccontextmanager
from pydoc import classname
from jj_api import get_redis_client
import aio_pika
from Demos.win32ts_logoff_disconnected import username
from fastapi import FastAPI
from sqlalchemy import Column, Integer, String, CHAR
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker

# ==================== 配置项 ====================
RABBITMQ_URL = "amqp://guest:guest@localhost:5672/pp"
DATABASE_URL = "mysql+aiomysql://root:jiangxingyu2005@localhost:3306/pp_tongzhi"
QUEUE_NAME = "dj_fapi"

# ==================== 全局资源（使用字典避免多进程赋值问题） ====================
mq_resources = {
    "connection": None,
    "channel": None,
    "consumer_task": None
}

# ==================== 异步SQLAlchemy初始化 ====================
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # 生产环境关闭echo，减少日志
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False  # 解决异步会话过期问题
)

Base = declarative_base()

# ==================== 数据模型 ====================
class User_class(Base):
    __tablename__ = "user_class"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(String(36), nullable=False, comment="uuid")
    class_uuid = Column(String(36), nullable=False, comment="班级uuid")
    quanxian = Column(CHAR(20), nullable=False)
    username = Column(String(255), nullable=False)
    classname = Column(String(255), nullable=False)

    # 解决UUID默认值问题：不在模型定义中设置，由业务层传入
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.uuid:
            self.uuid = str(uuid.uuid4())
        if not self.class_uuid:
            self.class_uuid = str(uuid.uuid4())

# ==================== 数据库工具函数 ====================
async def init_db():
    """首次运行时创建数据库表"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ 数据库表初始化完成")

# ==================== RabbitMQ核心逻辑 ====================
async def process_message(message: aio_pika.IncomingMessage):
    """消息处理核心函数（仅适配实际消息格式）"""
    async with message.process():
        try:
            # 解码并解析消息体
            body = message.body.decode('utf-8')
            data = json.loads(body)
            # ========== 关键修改：匹配实际字段名 ==========
            operation = data["operation"]  # 操作类型：create/update/delete
            sync_data = data["data"]       # 核心数据：原代码是sync_data，实际是data

            # ========== 数据库同步逻辑（完全匹配你的数据结构） ==========
            async with AsyncSessionLocal() as db:
                if operation == "create":
                    rs = await get_redis_client(4)
                    await rs.delete(sync_data["uuid"])
                    # 创建数据：使用消息里的id、quanxian、class_uuid、uuid
                    db_obj = User_class(
                        id=sync_data["id"],  # 直接使用消息里的id
                        quanxian=sync_data["quanxian"],
                        class_uuid=sync_data["class_uuid"],
                        uuid=sync_data["uuid"],
                        username=sync_data["username"],
                        classname=sync_data["classname"]
                    )
                    db.add(db_obj)
                    await db.commit()
                    print(f"✅ 创建成功：ID={sync_data['id']}")

                elif operation == "update":
                    # 更新数据：根据id找到记录，更新所有字段
                    print(sync_data)
                    db_obj = await db.get(User_class, sync_data["id"])
                    if db_obj:
                        db_obj.quanxian = sync_data["quanxian"]
                        db_obj.class_uuid = sync_data["class_uuid"]
                        db_obj.uuid = sync_data["uuid"]
                        db_obj.username = sync_data["username"]
                        db_obj.classname = sync_data["classname"]

                        await db.commit()
                        print(f"✅ 更新成功：ID={sync_data['id']}")
                    else:
                        print(f"❌ 更新失败：未找到ID={sync_data['id']}的记录")

                elif operation == "delete":
                    # 删除数据：根据id删除
                    db_obj = await db.get(User_class, sync_data["id"])
                    if db_obj:
                        await db.delete(db_obj)
                        await db.commit()
                        print(f"✅ 删除成功：ID={sync_data['id']}")
                    else:
                        print(f"❌ 删除失败：未找到ID={sync_data['id']}的记录")

        except Exception as e:
            print(f"❌ 消息处理失败：{str(e)}")
            traceback.print_exc()
async def start_mq_consumer():
    """启动MQ消费者（封装为独立函数）"""
    try:
        # 连接MQ（带超时和心跳）
        mq_resources["connection"] = await aio_pika.connect_robust(
            RABBITMQ_URL,
            timeout=10,
            heartbeat=60,
            client_properties={"connection_name": "fastapi-mq-consumer"}
        )

        # 创建通道并设置QOS
        mq_resources["channel"] = await mq_resources["connection"].channel()
        await mq_resources["channel"].set_qos(prefetch_count=5)  # 批量处理5条消息

        # 声明队列（幂等）
        queue = await mq_resources["channel"].declare_queue(
            QUEUE_NAME,
            durable=True,
            auto_delete=False
        )

        # 启动消费任务
        mq_resources["consumer_task"] = asyncio.create_task(queue.consume(process_message))
        print(f"✅ RabbitMQ消费者启动成功，监听队列：{QUEUE_NAME}")

    except Exception as e:
        print(f"❌ MQ消费者启动失败：{type(e).__name__} - {str(e)}")
        traceback.print_exc()
        raise  # 抛出异常，阻止应用启动

async def stop_mq_consumer():
    """停止MQ消费者并清理资源"""
    if mq_resources["consumer_task"]:
        mq_resources["consumer_task"].cancel()
        try:
            await mq_resources["consumer_task"]
        except asyncio.CancelledError:
            print("✅ MQ消费任务已取消")

    if mq_resources["channel"]:
        await mq_resources["channel"].close()
        print("✅ MQ通道已关闭")

    if mq_resources["connection"]:
        await mq_resources["connection"].close()
        print("✅ MQ连接已关闭")