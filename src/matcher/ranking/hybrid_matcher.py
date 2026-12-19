"""Deterministic hybrid resume ranking engine."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.taxonomy import extract_skills


DEFAULT_CONFIG = (
    Path(__file__).resolve().parents[3]
    / "config"
    / "ranking_weights.json"
)


class HybridMatcher:
    """Score a resume against a job using configurable hybrid weights."""

    COMPONENTS = (
        "mandatory_skill_coverage",
        "preferred_skill_coverage",
        "text_similarity_cosine",
        "experience_alignment",
    )

    def __init__(self, config_path: str | Path | None = None) -> None:
        path = Path(config_path) if config_path else DEFAULT_CONFIG

        with path.open("r", encoding="utf-8-sig") as handle:
            config = json.load(handle)

        self.weights = config["weights"]
        self.threshold = float(config["mandatory_skill_threshold"])
        self.score_cap = float(config["mandatory_score_cap"])

        if set(self.weights) != set(self.COMPONENTS):
            raise ValueError("Config must contain exactly the four ranking weights")

        if any(not 0 <= float(value) <= 1 for value in self.weights.values()):
            raise ValueError("Every ranking weight must be between 0 and 1")

        if abs(sum(self.weights.values()) - 1.0) > 1e-9:
            raise ValueError("Ranking weights must sum to 1.0")

        if not 0 <= self.threshold <= 1:
            raise ValueError("Mandatory threshold must be between 0 and 1")

        if not 0 <= self.score_cap <= 100:
            raise ValueError("Score cap must be between 0 and 100")

    @staticmethod
    def _canonicalize(skills: list[str]) -> set[str]:
        """Normalize skill names through the shared taxonomy."""
        result: set[str] = set()

        for skill in skills:
            extracted = extract_skills(skill)["canonical_skills"]

            if extracted:
                result.update(item.casefold() for item in extracted)
            else:
                fallback = re.sub(r"\s+", " ", skill.strip()).casefold()
                if fallback:
                    result.add(fallback)

        return result

    @staticmethod
    def _coverage(required: set[str], available: set[str]) -> float:
        if not required:
            return 0.0
        return len(required & available) / len(required)

    @staticmethod
    def _text_similarity(job: dict[str, Any], resume_text: str) -> float:
        job_text = " ".join(
            [str(job.get("title", ""))]
            + [str(skill) for skill in job.get("must_have", [])]
            + [str(skill) for skill in job.get("prefers", [])]
        )

        if not job_text.strip() or not resume_text.strip():
            return 0.0

        matrix = TfidfVectorizer().fit_transform([job_text, resume_text])
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])

    @staticmethod
    def _experience_alignment(
        job: dict[str, Any], resume: dict[str, Any]
    ) -> float:
        """Use explicit year evidence when available; otherwise stay neutral."""
        required = job.get("min_years_experience")
        actual = resume.get("years_experience")

        if required is None or actual is None:
            return 1.0

        required = float(required)
        actual = float(actual)

        if required < 0 or actual < 0:
            raise ValueError("Experience years cannot be negative")

        if required == 0:
            return 1.0

        return min(actual / required, 1.0)

    def score(
        self, job: dict[str, Any], resume: dict[str, Any]
    ) -> dict[str, Any]:
        """Return final score, skill matches, and component breakdown."""
        required = self._canonicalize(job.get("must_have", []))
        preferred = self._canonicalize(job.get("prefers", []))

        resume_text = str(resume.get("text", ""))
        detected = extract_skills(resume_text)["canonical_skills"]
        available = {skill.casefold() for skill in detected}

        matched_required = sorted(required & available)
        missing_required = sorted(required - available)

        mandatory_coverage = self._coverage(required, available)
        preferred_coverage = self._coverage(preferred, available)
        similarity = self._text_similarity(job, resume_text)
        experience = self._experience_alignment(job, resume)

        components = {
            "mandatory_skill_coverage": mandatory_coverage,
            "preferred_skill_coverage": preferred_coverage,
            "text_similarity_cosine": similarity,
            "experience_alignment": experience,
        }

        breakdown = {
            name: round(value * 100, 4)
            for name, value in components.items()
        }

        final_score = sum(
            self.weights[name] * components[name]
            for name in self.COMPONENTS
        ) * 100

        if mandatory_coverage < self.threshold:
            final_score = min(final_score, self.score_cap)

        return {
            "score": round(final_score, 4),
            "matched_required_skills": matched_required,
            "missing_required_skills": missing_required,
            "breakdown": breakdown,
        }
