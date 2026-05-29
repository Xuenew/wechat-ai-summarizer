# database/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import config

# 使用 pymysql 连接，从 config 中读取配置
# 格式: mysql+pymysql://用户名:密码@主机地址:端口/数据库名?charset=utf8mb4
DB_URL = f"mysql+pymysql://{config.DB_USER}:{config.DB_PASS}@{config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}?charset=utf8mb4"

engine = create_engine(
    DB_URL,
    pool_recycle=3600,  # 自动重连防断开
    echo=False          # 设置为 True 可以看 SQL 打印
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)