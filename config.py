
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads for health records (images, PDF) - path set in create_app to instance/uploads
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max per file
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp", "pdf"}

    # Commit 4 | Task 4: MySQL connection
    MYSQL_USER = os.environ.get("MYSQL_USER", "")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "")
    MYSQL_PORT = os.environ.get("MYSQL_PORT", "3308")
    MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://root:uday%402108"
        f"@localhost:3306/meditrack"
    )


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
