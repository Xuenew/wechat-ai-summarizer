import pymysql
import config


def init_database_and_tables():
    print("⏳ 1. 正在尝试连接 MySQL 服务器...")
    try:
        # 第一步：只连接 MySQL 基础服务，不指定具体的数据库名
        conn = pymysql.connect(
            host=config.DB_HOST,
            port=int(config.DB_PORT),
            user=config.DB_USER,
            password=config.DB_PASS,
            charset='utf8mb4'
        )
        cursor = conn.cursor()

        # 第二步：如果库不存在，则创建它（注意防重）
        print(f"⏳ 2. 检查并创建数据库: {config.DB_NAME}...")
        create_db_sql = f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
        cursor.execute(create_db_sql)
        cursor.close()
        conn.close()
        print(f"✅ 数据库 {config.DB_NAME} 准备就绪！")

    except Exception as e:
        print(f"❌ 数据库连接或创建失败，请检查 config.py 里的 MySQL 账号密码是否正确！\n错误信息: {e}")
        return

    # 第三步：建表。引入定义好的 Base 和 engine
    print("⏳ 3. 正在初始化数据表结构...")
    from database.database import engine
    from database.models import Base

    # create_all 内部自带 IF NOT EXISTS 逻辑，不会重复建表
    Base.metadata.create_all(bind=engine)
    print("✅ 所有表结构初始化完成！可以直接开始使用了。")


if __name__ == "__main__":
    init_database_and_tables()