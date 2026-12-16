from src.job_scraper.database.connection import Database
from src.job_scraper.database.repository import Repository
from src.job_scraper.scraper import JobScraper


def main():
    database = Database()
    scraper = JobScraper("https://jobvision.ir/jobs")
    scraper.open()
    scraper.scrape_jobs()
    scraper.close()




if __name__ == '__main__':
    main()
