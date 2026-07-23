import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if available
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Config:
    """Application Configuration Management."""

    BINANCE_API_KEY: str = os.getenv("BINANCE_API_KEY", "").strip()
    BINANCE_API_SECRET: str = os.getenv("BINANCE_API_SECRET", "").strip()
    BINANCE_BASE_URL: str = os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com").rstrip("/")
    
    # Root directory and logging path
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    LOG_DIR: Path = BASE_DIR / "logs"
    LOG_FILE: Path = LOG_DIR / "trading_bot.log"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

    @classmethod
    def validate_credentials(cls) -> bool:
        """Check if API Key and Secret are configured."""
        return bool(cls.BINANCE_API_KEY and cls.BINANCE_API_SECRET)
