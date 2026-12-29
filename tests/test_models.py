import pytest
from pydantic import ValidationError

from app.extraction.models import JobOffer, Salary

def salary(**changes) -> Salary:
    data = {
        "min": 15000, "max": 20000, "currency": "PLN",
        "period": "month", "basis": "gross", "contract": "uop",
    }
    return Salary(**(data | changes))

def offer(**changes) -> JobOffer:
    data = {
        "title": "Junior AI Engineer", "company": "Anthropic", "location": None,
        "work_mode": None, "seniority": None, "salaries": [],
        "required_skills": [], "nice_to_have_skills": [],
        "responsibilities": [], "languages": [], "min_years_experience": None,   
    }
    return JobOffer(**(data | changes))

def test_min_above_max_is_rejected():
    with pytest.raises(ValidationError, match="is above max"):
        salary(min=25000)

def test_salary_can_have_only_upper_limit():
    assert salary(min=None).max == 20000

def test_unkown_work_mode_is_rejected():
    with pytest.raises(ValidationError, match="work_mode"):
        offer(work_mode="invalid")

def test_only_eight_responsibilities_are_kept():
    tasks = [f"task {number}" for number in range(9)]

    assert offer(responsibilities=tasks).responsibilities == [
        f"task {number}" for number in range(8)
    ]