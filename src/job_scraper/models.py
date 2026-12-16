from dataclasses import dataclass, field


@dataclass
class SkillRequirement:
    name: str
    level: str | None = None


@dataclass
class Job:
    title: str
    url: str
    company: str | None = None
    location: str | None = None
    salary: str | None = None
    working_schedule: str | None = None
    employment_type: str | None = None
    description: str | None = None
    posted_at: str | None = None
    skills: list[SkillRequirement] | None = field(default_factory=list)