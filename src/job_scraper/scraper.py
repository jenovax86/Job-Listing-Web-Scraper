from selenium import webdriver
from chromedriver_py import binary_path
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    StaleElementReferenceException,
    ElementClickInterceptedException
)

from job_scraper.constants import WEBDRIVER_TIMEOUT
from models import Job, SkillRequirement


class JobScraper:
    JOB_CARDS_LOCATOR = (
        By.CSS_SELECTOR,
        "a.mobile-job-card"
    )
    ACTIVE_PAGE_LOCATOR = (
        By.CSS_SELECTOR,
        "li.pagination-page.active a.page-link"
    )
    PAGE_LINKS_LOCATOR = (
        By.CSS_SELECTOR,
        "li.pagination-page a.page-link"
    )
    LAST_PAGE_LOCATOR = (
        By.XPATH,
        "//a[contains(normalize-space(.), 'آخرین')]"
    )

    FIRST_PAGE_LOCATOR = (
        By.XPATH,
        "//a[contains(normalize-space(.), 'اولین')]"
    )

    def __init__(self, url: str, ):
        self._url = url
        self._service = Service(executable_path=binary_path)
        self._driver = webdriver.Chrome(service=self._service)
        self._wait = WebDriverWait(self._driver, WEBDRIVER_TIMEOUT)

    def open(self) -> None:
        self._driver.get(self._url)

    def close(self) -> None:
        self._driver.quit()

    def _get_visible_page_numbers(self) -> list[int]:
        elements = self._driver.find_elements(*self.PAGE_LINKS_LOCATOR)

        return sorted({
            int(element.text.strip())
            for element in elements
            if element.is_displayed()
               and element.text.strip().isdigit()
        })

    def _get_active_page_number(self) -> int:
        active_page = self._wait.until(
            EC.visibility_of_element_located(
                self.ACTIVE_PAGE_LOCATOR
            )
        )
        return int(active_page.text.strip())

    def _remove_job_alert(self) -> None:

        self._driver.execute_script("""
              document.querySelectorAll("button.jvt-btn-primary")
                  .forEach(button => {
                      if (button.innerText.includes(
                          "فعال سازی اطلاع رسانی شغلی"
                      )) {
                          button.remove();
                      }
                  });
          """)

    def _safe_click(self, locator: tuple) -> None:

        for attempt in range(3):

            try:
                self._remove_job_alert()
                element = self._wait.until(
                    EC.element_to_be_clickable(locator)
                )
                self._driver.execute_script(
                    """
                    arguments[0].scrollIntoView({
                        block: 'center',
                        inline: 'nearest'
                    });
                    """,
                    element
                )
                element = self._wait.until(
                    EC.element_to_be_clickable(locator)
                )

                element.click()

                return

            except ElementClickInterceptedException:

                if attempt == 2:
                    raise

                element = self._wait.until(
                    EC.element_to_be_clickable(locator)
                )

                self._driver.execute_script(
                    """
                    arguments[0].scrollIntoView({
                        block: 'start',
                        inline: 'nearest'
                    });

                    window.scrollBy(0, -120);
                    """,
                    element
                )
            except StaleElementReferenceException:
                if attempt == 2:
                    raise

    def _get_last_page(self) -> int:
        current_page = self._get_active_page_number()
        self._safe_click(self.LAST_PAGE_LOCATOR)
        self._wait.until(
            lambda driver: (
                    self._get_active_page_number() != current_page
            )
        )

        return self._get_active_page_number()

    def _go_to_first_page(self) -> None:

        if self._get_active_page_number() == 1:
            return

        self._safe_click(self.FIRST_PAGE_LOCATOR)
        self._wait.until(
            lambda driver: (
                    self._get_active_page_number() == 1
            )
        )

    def _get_card_urls(self) -> list[str]:

        return self._driver.execute_script("""
            return Array.from(
                document.querySelectorAll("a.mobile-job-card")
            ).map(card => card.href);
        """)

    def _click_page(self, page_number: int) -> None:
        if self._get_active_page_number() == page_number:
            return

        page_locator = (
            By.XPATH,
            f"//li[contains(@class, 'pagination-page')]/a"
            f"[normalize-space()='{page_number}']"
        )
        previous_urls = self._get_card_urls()

        self._safe_click(page_locator)

        self._wait.until(
            lambda driver: (
                    self._get_active_page_number() == page_number
            )
        )
        self._wait.until(
            lambda driver: (
                    bool(urls := self._get_card_urls())
                    and urls != previous_urls
            )
        )

    def get_jobs(self) -> list[Job]:
        cards = self._driver.execute_script("""
                return Array.from(
                    document.querySelectorAll("a.mobile-job-card")
                ).map(card => {
                    const company = card.querySelector(
                        "a[href^='/companies/']"
                    );

                    const location = card.querySelector(
                        "div.jvt-whitespace-nowrap span"
                    );

                    const posted = card.querySelector(
                        ".label-01 span"
                    );

                    const logo = card.querySelector("img"); 

                    return {
                        title: card.querySelector(
                            ".job-card-title"
                        )?.innerText.trim() || null,

                        url: card.href,

                        company: company?.innerText.trim() || null,

                        location: location?.innerText.trim() || null,
                        posted_at: posted?.innerText.trim() || null,

                    };
                });
            """)
        jobs = []
        for card in cards:
            if not card['title'] or not card['url']:
                continue
            jobs.append(Job(
                title=card['title'],
                url=card['url'],
                company=card['company'],
                location=card['location'],
                posted_at=card['posted_at'],
            ))
        return jobs

    def get_job_details(self, job: Job) -> Job:
        self._driver.get(job.url)

        self._wait.until(
            EC.presence_of_element_located(
                (By.TAG_NAME, "body")
            )
        )
        salary_elements = self._driver.find_elements(By.CSS_SELECTOR, "div.yn_price")
        job.salary = (salary_elements[0].text.strip() if salary_elements else None)
        skill_elements = self._driver.find_elements(By.CSS_SELECTOR,
                                                    "span.jvt-inline-block.jvt-bg-white.text-black.jvt-border.jvt-border-black.jvt-rounded.jvt-px-2")
        job.skills = [SkillRequirement(name=skill.text.strip()) for skill in skill_elements if skill.text.strip()]
        description_element = self._driver.find_elements(
            By.CSS_SELECTOR,
            '[dir="ltr"]'
        )

        job.description = (
            description_element[0].text.strip()
            if description_element else None
        )

        return job

    def scrape_jobs(self) -> list[Job]:
        last_page = self._get_last_page()
        self._go_to_first_page()

        all_jobs = []

        for page in range(1, last_page + 1):
            print(f"Scraping page {page}/{last_page}")

            jobs = self.get_jobs()
            all_jobs.extend(jobs)

            if page < last_page:
                self._click_page(page + 1)

        return all_jobs
