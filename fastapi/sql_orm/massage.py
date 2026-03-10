
import uuid

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, CHAR
DATABASE_URL = "mysql+aiomysql://root:jiangxingyu2005@localhost:3306/pp_tongzhi"
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # 生产环境关闭echo，减少日志
    pool_size=10,
    max_overflow=20,
)

Base = declarative_base()
class Massage(Base):
    __tablename__ = "massage"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_uuid = Column(String(36), nullable=False, comment="uuid")
    class_uuid = Column(String(36), nullable=False, comment="班级uuid")
    content = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    username = Column(String(255), nullable=False)
    classname = Column(String(255), nullable=False)
    time = Column(String(255), nullable=False)


    # 解决UUID默认值问题：不在模型定义中设置，由业务层传入
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.user_uuid:
            self.uuid = str(uuid.uuid4())
        if not self.class_uuid:
            self.class_uuid = str(uuid.uuid4())

# ==================== 数据库工具函数 ====================
async def init_massagedb():
    """首次运行时创建数据库表"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ 数据库表初始化完成")
