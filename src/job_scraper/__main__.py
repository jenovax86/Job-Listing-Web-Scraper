import logging

from job_scraper.logging_config import configure_logging
from src.job_scraper.scraper import JobScraper


def main():
    configure_logging()
    logger = logging.getLogger(__name__)

    logger.info("Starting Job Scraper")
    scraper = JobScraper("https://jobvision.ir/jobs")
    scraper.open()

    try:
        scraper.scrape_jobs()
        scraper.scrape_job_details()
    finally:
        scraper.close()
    logger.info("Finished Job Scraper")


if __name__ == '__main__':
    main()
