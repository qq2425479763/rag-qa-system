import os
from dotenv import load_dotenv

load_dotenv()

# DeepSeek (兼容 OpenAI 接口)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# SQLite（本地文件数据库，零安装，开发完成后可换成 MySQL）
SQLITE_URL = os.getenv("SQLITE_URL", "sqlite:///./rag_qa.db")

# ChromaDB（向量存储，存文档的"语义数字指纹"）
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")

# JWT 认证配置
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))  # 默认24小时
