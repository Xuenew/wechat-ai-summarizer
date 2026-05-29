# ==========================================
# 业务逻辑与 AI 路由配置
# 注意 文件名称改为 config
# ==========================================
ANALYZE_WITH_SENDER = True
PROCESS_IMAGES = True

# 临时图片目录 (阅后即焚)
IMAGE_SAVE_PATH = "./downloaded_images"

# 💡 核心：定义你的 AI 路由策略
TEXT_MODEL_PROVIDER = "deepseek"   # 负责文本总结的模型 (deepseek / alibaba 等)
VISION_MODEL_PROVIDER = "alibaba"  # 负责看图的模型 (alibaba 等)


# ==========================================
# 数据库与企微配置 (保持你原来的填写即可)
# ==========================================
DB_USER = "root"
DB_PASS = ""
DB_HOST = "127.0.0.1"
DB_PORT = "3306"
DB_NAME = "wechat_ai_db"

WECHAT_TOKEN = ""
WECHAT_ENCODING_AES_KEY = ""
WECHAT_CORP_ID = ""
WECHAT_APP_SECRET = ""
WECHAT_AGENT_ID = ""

KF_SECRET = ""
KF_TOKEN = ""
KF_ENCODING_AES_KEY = ""

DEEPSEEK_API_KEY = ""
ALIBABA_API_KEY = ""


