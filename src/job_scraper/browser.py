import logging

from chromedriver_py import binary_path
from selenium import webdriver
from selenium.common import StaleElementReferenceException, ElementClickInterceptedException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from job_scraper.constants import WEBDRIVER_TIMEOUT, MAX_RETRY_ATTEMPTS, SCROLL_CENTER, SCROLL_NEAREST, SCROLL_START

logger = logging.getLogger(__name__)


class Browser:
    def __init__(self, headless=False):
        self._options = Options()
        if headless:
            self._options.add_argument("--headless")
        self._driver = webdriver.Chrome(service=Service(executable_path=binary_path), options=self._options)
        self._wait = WebDriverWait(self._driver, WEBDRIVER_TIMEOUT)

    @property
    def driver(self) -> webdriver.Chrome:
        return self._driver

    @property
    def wait(self) -> WebDriverWait:
        return self._wait

    def open(self, url: str) -> None:
        self._driver.get(url)

    def close(self) -> None:
        self._driver.quit()

    def _scroll_into_view(
            self,
            element: WebElement,
            block: str = SCROLL_CENTER,
    ) -> None:

        self._driver.execute_script(
            """
            arguments[0].scrollIntoView({
                block: arguments[1],
                inline: arguments[2],
                behavior: 'instant'
            });
            """,
            element,
            block,
            SCROLL_NEAREST,
        )

    def safe_click(self, locator: tuple[str, str]) -> None:

        for attempt in range(MAX_RETRY_ATTEMPTS):
            logger.info(f"Attempt {attempt}")

            try:
                element = self._wait.until(
                    EC.element_to_be_clickable(locator)
                )
                block = SCROLL_CENTER if attempt == 0 else SCROLL_START
                self._scroll_into_view(element, block)
                element.click()
                return

            except (ElementClickInterceptedException, StaleElementReferenceException):

                if attempt == MAX_RETRY_ATTEMPTS - 1:
                    raise
