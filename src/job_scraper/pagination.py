import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from job_scraper.browser import Browser
from job_scraper.constants import PAGE_QUERY_PARAM

logger = logging.getLogger(__name__)

class JobPagination:
    JOB_CARDS_LOCATOR = (
        By.CSS_SELECTOR,
        "a.mobile-job-card"
    )
    ACTIVE_PAGE_LOCATOR = (
        By.CSS_SELECTOR,
        "li.pagination-page.active a.page-link"
    )
    LAST_PAGE_LOCATOR = (
        By.XPATH,
        "//a[contains(normalize-space(.), 'آخرین')]"
    )

    FIRST_PAGE_LOCATOR = (
        By.XPATH,
        "//a[contains(normalize-space(.), 'اولین')]"
    )

    def __init__(self, browser: Browser, url: str) -> None:
        self._browser = browser
        self._url = url

    def _get_active_page_number(self) -> int:
        active_page = self._browser.wait.until(
            EC.visibility_of_element_located(
                self.ACTIVE_PAGE_LOCATOR
            )
        )
        return int(active_page.text.strip())

    def _remove_job_alert(self) -> None:

        self._browser.driver.execute_script("""
              document.querySelectorAll("button.jvt-btn-primary")
                  .forEach(button => {
                      if (button.innerText.includes(
                          "فعال سازی اطلاع رسانی شغلی"
                      )) {
                          button.remove();
                      }
                  });
          """)

    def _safe_click(self, locator: tuple[str, str]) -> None:
        self._remove_job_alert()
        self._browser.safe_click(locator)

    def navigate_to_page(self, page_number: int) -> None:

        url = f"{self._url}?{PAGE_QUERY_PARAM}={page_number}"

        logger.info(f"Requested page: {page_number}")
        logger.info(f"Navigating to: {url}")

        self._browser.driver.get(url)

        logger.info(f"Current URL: {self._browser.driver.current_url}")
        logger.info(f"Page title: {self._browser.driver.title}")

        self._browser.wait.until(
            EC.presence_of_all_elements_located(
                self.JOB_CARDS_LOCATOR
            ),
            message=f"Job cards not loaded on page {page_number}"
        )

        self._browser.wait.until(
            EC.visibility_of_element_located(
                self.ACTIVE_PAGE_LOCATOR
            ),
            message="Active page element not found"
        )

        active_page = self._get_active_page_number()

        logger.info(f"Requested page: {page_number}")
        logger.info(f"Actual page: {active_page}")

        if active_page != page_number:
            logger.warning(
                f"Actual page: {active_page} != Page number: {page_number}")
            raise RuntimeError(
                f"Expected page {page_number}, "
                f"but received page {active_page}"
            )

    def get_last_page(self) -> int:
        current_page = self._get_active_page_number()
        self._safe_click(self.LAST_PAGE_LOCATOR)
        self._browser.wait.until(
            lambda driver: (
                    self._get_active_page_number() != current_page
            )
        )

        return self._get_active_page_number()

    def _go_to_first_page(self) -> None:

        if self._get_active_page_number() == 1:
            return

        self._safe_click(self.FIRST_PAGE_LOCATOR)
        self._browser.wait.until(
            lambda driver: (
                    self._get_active_page_number() == 1
            )
        )

    def _get_card_urls(self) -> list[str]:

        return self._browser.driver.execute_script("""
            return Array.from(
                document.querySelectorAll("a.mobile-job-card")
            ).map(card => card.href);
        """)

    def click_page(self, page_number: int) -> None:
        if self._get_active_page_number() == page_number:
            return

        page_locator = (
            By.XPATH,
            f"//li[contains(@class, 'pagination-page')]/a"
            f"[normalize-space()='{page_number}']"
        )
        previous_urls = self._get_card_urls()

        self._safe_click(page_locator)

        self._browser.wait.until(
            lambda driver: (
                    self._get_active_page_number() == page_number
            )
        )
        self._browser.wait.until(
            lambda driver: (
                    bool(urls := self._get_card_urls())
                    and urls != previous_urls
            )
        )
