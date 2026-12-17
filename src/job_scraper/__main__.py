from src.job_scraper.scraper import JobScraper


def main():
    scraper = JobScraper("https://jobvision.ir/jobs")
    scraper.open()
    scraper.scrape_jobs()
    scraper.scrape_job_details()
    scraper.close()


if __name__ == '__main__':
    main()
