import logging

from job_scraper.browser import Browser
from job_scraper.constants import PAGE_INCREMENT
from job_scraper.database.connection import Database
from job_scraper.database.repository import Repository
from job_scraper.extractor import JobExtractor
from job_scraper.pagination import JobPagination

logger = logging.getLogger(__name__)

class JobScraper:

    def __init__(self, url: str):
        self._url = url
        self._browser = Browser(headless=False)
        self._pagination = JobPagination(self._browser, self._url)
        self._extractor = JobExtractor(self._browser)
        self._repository = Repository(Database())

    def open(self) -> None:
        self._browser.open(self._url)

    def close(self) -> None:
        self._browser.close()

    def scrape_jobs(self) -> None:

        last_completed_page = self._repository.get_last_completed_page()
        start_page = last_completed_page + PAGE_INCREMENT
        last_page = self._pagination.get_last_page()

        if start_page > last_page:
            logger.info(f"Already scraped till page {last_page}")
            return

        self._pagination.navigate_to_page(start_page)

        for page in range(start_page, last_page + PAGE_INCREMENT):

            logger.info(f"Scraping page {page}/{last_page}")

            jobs = self._extractor.get_jobs()

            if not jobs:
                raise RuntimeError(f"No jobs found on page {page}")

            self._repository.save_jobs_in_each_page(page, jobs)

            if page < last_page:
                next_page = page + PAGE_INCREMENT
                self._pagination.click_page(next_page)

    def scrape_job_details(self) -> None:
        jobs = self._repository.get_pending_jobs()
        for job in jobs:
            logger.info(f"Scraping job details for {job.url}")
            updated_job = self._extractor.get_job_details(job)
            self._repository.update_job_details(updated_job)
