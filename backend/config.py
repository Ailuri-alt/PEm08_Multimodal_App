"""
Конфигурация приложения
"""
import logging
import sys
from io import TextIOWrapper
from pathlib import Path
from pydantic import SecretStr
from pydantic_settings import BaseSettings


PROJECT_ROOT = Path(__file__).resolve().parents[1]

# === Настройка логирования ===
def setup_logging():
    """Настройка логирования для всего приложения"""
    if isinstance(sys.stdout, TextIOWrapper):
        # Сохраняем кодировку консоли, даже если часть символов в ней недоступна.
        sys.stdout.reconfigure(errors="replace")

    log_format = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Основной логгер
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Уменьшаем логи от сторонних библиотек
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("google_genai").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("selenium").setLevel(logging.WARNING)
    logging.getLogger("WDM").setLevel(logging.WARNING)
    
    return logging.getLogger("competitor_monitor")

# Инициализация логгера
logger = setup_logging()


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Gemini Developer API
    gemini_free_api_key: SecretStr = SecretStr("")
    gemini_text_model: str = ""
    gemini_vision_model: str = ""
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # История
    history_file: str = "history.json"
    max_history_items: int = 10
    
    # Парсер
    parser_timeout: int = 10
    parser_user_agent: str = ""
    competitor_urls: dict[str, str] = {
        "ЭПОХА ИИ": "https://epokha.ai/blog/ai-sotrudnik-dlya-biznesa-2026",
        "НейроБ2Б": "https://neurob2b.tech/service/ai-avtomatizatsiya-sayta/",
        "AVAT Studio": "https://avat.studio/services/ai-implementation/",
        "EFIMOV": "https://www.efimov.agency/services/avtomatizatsiya-protsessov/",
    }
    
    class Config:
        env_file = PROJECT_ROOT / ".env"
        extra = "ignore"


settings = Settings()

