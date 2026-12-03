"""应用配置：所有可变参数都从环境变量 / .env 读取，代码里不再写死数据库密码。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FRONT_DIST = BASE_DIR.parent / "front" / "dist"


def _load_dotenv():
    """有 python-dotenv 就加载 back/.env，没有也能用系统环境变量。"""
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(env_file)


_load_dotenv()


def _env_bool(name, default=False):
    return os.getenv(name, "1" if default else "0").strip().lower() in {"1", "true", "yes"}


class Config:
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-change-me")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 请求体上限 2MB

    # MySQL
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "user_acc")
    DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "5"))

    # 开发时前端在 8080，跨域携带 Cookie 需要显式列出来源
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:8080,http://127.0.0.1:8080",
        ).split(",")
        if origin.strip()
    ]

    # 生产模式：如果 front/dist 已构建，由 Flask 同时托管前端页面
    FRONT_DIST = str(FRONT_DIST)
    SERVE_FRONTEND = _env_bool("SERVE_FRONTEND", True)
