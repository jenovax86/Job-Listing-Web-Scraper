import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from job_scraper.browser import Browser
from job_scraper.models import Job, SkillRequirement

logger = logging.getLogger(__name__)


class JobExtractor:
    SALARY_LOCATOR = (
        By.CSS_SELECTOR,
        "div.yn_price"
    )

    SKILLS_LOCATOR = (
        By.CSS_SELECTOR,
        "span.jvt-inline-block.jvt-bg-white.text-black"
        ".jvt-border.jvt-border-black.jvt-rounded.jvt-px-2"
    )

    DESCRIPTION_LOCATOR = (
        By.CSS_SELECTOR,
        '[dir="ltr"]'
    )
    BODY_LOCATOR = (
        By.TAG_NAME,
        "body"
    )
    WORKING_SCHEDULE_LOCATOR = (
        By.XPATH,
        "//*[normalize-space()='روز و ساعت کاری']/following-sibling::*[1]"
    )

    EMPLOYMENT_TYPE_LOCATOR = (
        By.XPATH,
        "//*[normalize-space()='نوع همکاری']/following-sibling::*[1]"
    )

    def __init__(self, browser: Browser) -> None:
        self._browser = browser

    def get_jobs(self) -> list[Job]:
        cards = self._browser.driver.execute_script("""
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
            logger.info(f"{card['title']}: {card['url']}")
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

    def _get_optional_text(self, locator: tuple[str, str]) -> str | None:
        elements = self._browser.driver.find_elements(*locator)
        if not elements:
            return None

        return elements[0].text.strip() or None

    def _get_skills(self) -> list[SkillRequirement]:

        elements = self._browser.driver.find_elements(
            *self.SKILLS_LOCATOR
        )

        return [
            SkillRequirement(name=element.text.strip())
            for element in elements
            if element.text.strip()
        ]

    def get_job_details(self, job: Job) -> Job:

        self._browser.open(job.url)

        self._browser.wait.until(
            EC.presence_of_element_located(self.BODY_LOCATOR)
        )

        job.salary = self._get_optional_text(
            self.SALARY_LOCATOR
        )

        job.working_schedule = self._get_optional_text(
            self.WORKING_SCHEDULE_LOCATOR
        )

        job.employment_type = self._get_optional_text(
            self.EMPLOYMENT_TYPE_LOCATOR
        )

        job.description = self._get_optional_text(
            self.DESCRIPTION_LOCATOR
        )

        job.skills = self._get_skills()

        return job
