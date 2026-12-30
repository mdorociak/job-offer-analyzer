from app.extraction.offers import extract_offer
from tests.fakes import FakeLLM

OFFER = "Junior AI Engineer, Anthropic. Wymagany Python. Mile widziany Docker."

def answer(**changes) -> dict:
    data = {
        "title": "Junior AI Engineer", 
        "company": "Anthropic", 
        "location": None,
        "work_mode": None, 
        "seniority": "junior", 
        "salaries": [],
        "required_skills": [], 
        "nice_to_have_skills": [],
        "responsibilities": [], 
        "languages": [], 
        "min_years_experience": None,
    }
    return data | changes

def test_only_skills_with_a_real_quote_are_kept():
    llm = FakeLLM(answer(
        required_skills=[
            {"name": "Python", "evidence": "Wymagany Python"},
            {"name": "Kubernetes", "evidence": "znajomość Kubernetes"},
        ],
        nice_to_have_skills=[
            {"name": "Docker", "evidence": "Mile widziany Docker"},
            {"name": "AWS", "evidence": "AWS będzie atutem"},
        ],
    ))

    offer = extract_offer(llm, OFFER)

    assert [skill.name for skill in offer.required_skills] == ["Python"]
    assert [skill.name for skill in offer.nice_to_have_skills] == ["Docker"]

def test_the_offer_is_sent_as_text_not_as_instructions():
    llm = FakeLLM(answer())
    extract_offer(llm, OFFER)

    request = llm.requests[0]
    
    assert OFFER in request["text"]
    assert request["system"]
    assert OFFER not in request["system"]