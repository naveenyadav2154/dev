from functools import lru_cache
import os


class Settings:
    """Application settings loaded from environment variables"""

    def __init__(self):
        # Database - use SQLite by default for easy local development
        # For PostgreSQL, set: DATABASE_URL=postgresql://user:pass@localhost/dbname
        self.database_url = os.getenv(
            "DATABASE_URL",
            "sqlite:///./finance_app.db"  # Default to SQLite
        )

        # JWT
        self.secret_key = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
        self.algorithm = os.getenv("ALGORITHM", "HS256")
        self.access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

        # Application
        self.app_name = os.getenv("APP_NAME", "AI Personal Finance Agent")
        self.debug = os.getenv("DEBUG", "false").lower() == "true"

        # Regional Settings
        self.timezone = os.getenv("TIMEZONE", "Asia/Kolkata")  # IST
        self.currency = os.getenv("CURRENCY", "INR")  # Indian Rupees
        self.currency_symbol = os.getenv("CURRENCY_SYMBOL", "₹")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
