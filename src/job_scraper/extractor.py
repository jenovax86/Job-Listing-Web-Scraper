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
        "span.jvt-inline-block.jvt-bg-white.jvt-text-black"
        ".jvt-border.jvt-border-black.jvt-rounded",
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
        elements = self._browser.driver.find_elements(*self.SKILLS_LOCATOR)
        names = (element.text.strip() for element in elements)
        return [SkillRequirement(name=name) for name in names if name]

    def get_job_details(self, job: Job) -> Job:
        self._browser.open(job.url)
        self._browser.wait.until(EC.presence_of_element_located(self.BODY_LOCATOR))
        details = self._browser.driver.execute_script(
            """
            const [salary, schedule, employment, skills] = arguments[0];

            const text = element => element?.innerText?.trim() || null;
            const css = selector => text(document.querySelector(selector));
            const xpath = expression => text(document.evaluate(
                expression,
                document,
                null,
                XPathResult.FIRST_ORDERED_NODE_TYPE,
                null
            ).singleNodeValue);

            return {
                salary: css(salary),
                working_schedule: xpath(schedule),
                employment_type: xpath(employment),
                skills: Array.from(document.querySelectorAll(skills), text).filter(Boolean)
            };
            """,
            [
                self.SALARY_LOCATOR[1],
                self.WORKING_SCHEDULE_LOCATOR[1],
                self.EMPLOYMENT_TYPE_LOCATOR[1],
                self.SKILLS_LOCATOR[1],
            ],
        )
        job.salary = details["salary"]
        job.working_schedule = details["working_schedule"]
        job.employment_type = details["employment_type"]
        job.skills = []
        for text in dict.fromkeys(details["skills"]):
            name, separator, level = text.rpartition(" - ")

            if not separator:
                name = text
                level = ""

            name = name.strip()
            if name:
                job.skills.append(
                    SkillRequirement(name=name, level=level.strip() or None)
                )
        logger.info("Raw skills for %s: %r", job.url, details["skills"])
        return job
