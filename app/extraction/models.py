from enum import StrEnum
from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator

class WorkMode(StrEnum):
    ONSITE = "onsite"
    HYBRID = "hybrid"
    REMOTE = "remote"

class Currency(StrEnum):
    PLN = "PLN"
    EUR = "EUR"
    USD = "USD"

class Seniority(StrEnum):
    INTERN = "intern"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"

class Period(StrEnum):
    HOUR = "hour"
    DAY = "day"
    MONTH = "month"
    YEAR = "year"

class Basis(StrEnum):
    GROSS = "gross"
    NET = "net"

class Contract(StrEnum):
    UOP = "uop"
    B2B = "b2b"
    ZLECENIE = "zlecenie"



class Salary(BaseModel):
    min: float | None = Field(description="Lower bound. Null for 'up to X'.")
    max: float | None = Field(description="Upper bound. Null for 'from X'.")
    currency: Currency | None = Field(description="Null when not stated or not in the list.")
    period: Period | None = Field(description="Null when offer doesn't say.")
    basis: Basis | None = Field(description="Null when offer doesn't say gross or net.")
    contract: Contract | None = Field(description="Null when offer doesn't say.")

    @model_validator(mode="after")
    def min_is_not_above_max(self) -> Self:
        if self.min is not None and self.max is not None and self.min > self.max:
            raise ValueError(f"min {self.min} is above max {self.max}")
        return self

class Skill(BaseModel):
    name: str
    evidence: str = Field(description="Quote copied exactly from the offer.")

class Language(BaseModel):
    language: str
    level: str | None

class JobOffer(BaseModel):
    title: str
    company: str
    location: str | None = Field(description="City only, without the street. Null when the offer doesn't say.")
    work_mode: WorkMode | None = Field(description="Null when offer doesn't say. Don't infer it from the location.")
    seniority: Seniority | None = Field(description="Null when the offer doesn't say.")
    salaries: list[Salary] = Field(description="One entry per contract type. Empty when no salary given.")
    required_skills: list[Skill]
    nice_to_have_skills: list[Skill]
    responsibilities: list[str] = Field(description="At most 8, the most important ones.")
    languages: list[Language]
    min_years_experience: float | None = Field(description="Null when the offer doesn't say.")

    @field_validator("responsibilities")
    @classmethod
    def keep_at_most_eight(cls, value: list[str]) -> list[str]:
        return value[:8]
