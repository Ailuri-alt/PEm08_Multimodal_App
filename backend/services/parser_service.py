"""
Сервис для парсинга веб-страниц через Selenium Chrome
"""
import asyncio
import time
import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Optional

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

from backend.config import settings

# Логгер для сервиса
logger = logging.getLogger("competitor_monitor.parser")


MAX_PAGE_TEXT_CHARS = 32_000

READ_PAGE = """
const main = Array.from(document.querySelectorAll('main, [role="main"], article'))
    .find(element => element.getClientRects().length) || document.body;
const text = main?.innerText?.trim();
if (!text) return null;

const heading = main.querySelector('h1') || document.querySelector('h1');
const firstParagraph = Array.from(main.querySelectorAll('p'))
    .filter(element => element.getClientRects().length)
    .map(element => element.innerText.trim())
    .find(paragraph => paragraph.length > 50);
return {
    title: document.title.trim() || null,
    h1: heading?.innerText?.trim() || null,
    firstParagraph: firstParagraph || null,
    text
};
"""


@dataclass
class ParsedPage:
    """Результат работы браузера, включая входные данные для Gemini."""

    url: Optional[str] = None
    title: Optional[str] = None
    h1: Optional[str] = None
    first_paragraph: Optional[str] = None
    page_text: str = ""
    screenshot_bytes: Optional[bytes] = None
    error: Optional[str] = None


class ParserService:
    """Парсинг веб-страниц через Chrome с созданием скриншота"""
    
    def __init__(self):
        logger.info("=" * 50)
        logger.info("Инициализация Parser сервиса")
        logger.info(f"  Timeout: {settings.parser_timeout} сек")
        
        self.timeout = settings.parser_timeout
        self._executor = ThreadPoolExecutor(max_workers=2)
        
        logger.info("Parser сервис инициализирован ✓")
        logger.info("=" * 50)
    
    def _create_driver(self) -> webdriver.Chrome:
        """Создать новый экземпляр Chrome драйвера"""
        logger.info("  🌐 Создание Chrome драйвера...")
        start_time = time.time()
        
        options = Options()
        options.page_load_strategy = "eager"
        options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        if settings.parser_user_agent:
            options.add_argument(f"--user-agent={settings.parser_user_agent}")
        
        logger.debug("  Опции Chrome настроены")
        logger.info("  📥 Загрузка ChromeDriver...")
        
        # Автоматическая установка ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        elapsed = time.time() - start_time
        logger.info(f"  ✓ Chrome драйвер создан за {elapsed:.2f} сек")
        
        return driver
    
    def _wait_for_page(self, driver: webdriver.Chrome) -> dict:
        latest = None
        stable_since = 0.0

        def content_ready(browser):
            nonlocal latest, stable_since
            snapshot = browser.execute_script(READ_PAGE)
            if not snapshot:
                return False

            now = time.monotonic()
            if latest is None or snapshot["text"] != latest["text"]:
                stable_since = now
            latest = snapshot
            return snapshot if now - stable_since >= min(2, self.timeout / 2) else False

        try:
            return WebDriverWait(driver, self.timeout).until(content_ready)
        except TimeoutException:
            if latest:
                return latest
            raise

    def _parse_sync(self, url: str) -> ParsedPage:
        """Прочитать видимое содержимое страницы и получить скриншот."""
        logger.info("Парсинг страницы: %s", url)
        started = time.monotonic()
        driver = None

        try:
            driver = self._create_driver()
            driver.set_page_load_timeout(self.timeout)
            driver.get(url)

            status = driver.execute_script(
                "return performance.getEntriesByType('navigation')[0]?.responseStatus || 0;"
            )
            if status >= 400:
                return ParsedPage(error=f"Сайт вернул HTTP {status}.")

            data = self._wait_for_page(driver)
            title = data["title"]
            h1 = data["h1"]
            headings = {heading.casefold() for heading in (title, h1) if heading}
            blocked_headings = {
                "access denied", "attention required!", "just a moment...",
                "checking your browser", "проверка безопасности", "доступ запрещён",
            }
            if headings & blocked_headings:
                return ParsedPage(error="Сайт показал страницу ограничения доступа.")

            lines = []
            length = 0
            for raw_line in data["text"].splitlines():
                cells = [" ".join(cell.split()) for cell in raw_line.split("\t")]
                if not any(cells):
                    continue
                line = " | ".join(cells)
                if lines and line == lines[-1]:
                    continue
                if length + len(line) + 1 > MAX_PAGE_TEXT_CHARS:
                    break
                lines.append(line)
                length += len(line) + 1

            # На страницах с одним длинным блоком сохраняем начало видимого текста.
            page_text = "\n".join(lines) or data["text"][:MAX_PAGE_TEXT_CHARS]
            screenshot_bytes = None
            try:
                screenshot_bytes = driver.get_screenshot_as_png()
            except WebDriverException:
                logger.warning("Скриншот недоступен. Продолжаем анализ по тексту.")

            logger.info(
                "Страница прочитана за %.2f сек, текст: %s символов, скриншот: %s",
                time.monotonic() - started, len(page_text), bool(screenshot_bytes),
            )
            return ParsedPage(
                url=driver.current_url,
                title=title,
                h1=h1,
                first_paragraph=data["firstParagraph"],
                page_text=page_text,
                screenshot_bytes=screenshot_bytes,
            )
        except TimeoutException:
            logger.warning("Истекло время ожидания страницы: %s", url)
            return ParsedPage(error="Превышено время ожидания загрузки страницы.")
        except WebDriverException as exc:
            details = exc.msg or ""
            logger.warning("Ошибка Chrome при загрузке %s: %s", url, details[:200])
            for code, message in (
                ("ERR_NAME_NOT_RESOLVED", "Не удалось найти сайт по указанному адресу."),
                ("ERR_CONNECTION_REFUSED", "Сайт отклонил соединение."),
                ("ERR_CONNECTION_TIMED_OUT", "Превышено время ожидания соединения."),
            ):
                if code in details:
                    return ParsedPage(error=message)
            return ParsedPage(error=f"Ошибка браузера: {details[:200]}")
        except Exception as exc:
            logger.exception("Не удалось получить содержимое страницы: %s", url)
            return ParsedPage(error=f"Ошибка при загрузке страницы: {str(exc)[:200]}")
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception as exc:
                    logger.warning("Ошибка при закрытии Chrome: %s", exc)

    async def parse_url(self, url: str) -> ParsedPage:
        """Получить страницу через Chrome в потоке Selenium."""
        url = url.strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self._executor, self._parse_sync, url)

    async def close(self):
        """Закрыть executor"""
        logger.info("Закрытие Parser сервиса...")
        self._executor.shutdown(wait=False)
        logger.info("Parser сервис закрыт ✓")


# Глобальный экземпляр
logger.info("Создание глобального экземпляра Parser сервиса...")
parser_service = ParserService()
