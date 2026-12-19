import pytest

from matcher.ranking import HybridMatcher


@pytest.fixture
def matcher():
    return HybridMatcher()


def test_mandatory_skill_cap_is_applied(matcher):
    job = {
        "title": "Python Developer",
        "must_have": ["Python", "pandas", "Docker", "FastAPI"],
        "prefers": ["Git"],
    }

    resume = {
        "text": "Python developer with basic Python programming experience."
    }

    result = matcher.score(job, resume)

    assert result["score"] <= 55.0
    assert result["matched_required_skills"] == ["python"]
    assert len(result["missing_required_skills"]) == 3


def test_all_component_scores_are_between_zero_and_100(matcher):
    job = {
        "title": "Junior Machine Learning Engineer",
        "must_have": ["Python", "scikit-learn", "pandas"],
        "prefers": ["FastAPI", "Docker"],
    }

    resume = {
        "text": (
            "Python, scikit-learn, pandas, FastAPI and Docker. "
            "Built a machine learning classification project."
        )
    }

    result = matcher.score(job, resume)

    assert 0 <= result["score"] <= 100

    for component_score in result["breakdown"].values():
        assert 0 <= component_score <= 100


def test_missing_experience_requirement_uses_neutral_alignment(matcher):
    job = {
        "title": "Python Developer",
        "must_have": ["Python"],
        "prefers": [],
    }

    resume = {"text": "Python developer and software engineer."}

    result = matcher.score(job, resume)

    assert result["breakdown"]["experience_alignment"] == 100.0
