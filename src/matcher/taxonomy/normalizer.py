"""Extract and normalize skills using the project's JSON taxonomy."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any


_TAXONOMY_PATH = Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"
# Characters that can be part of programming-language / package names.  Keeping
# them out of the lookarounds prevents partial matches such as R in React,
# Go in Google, or Java in JavaScript.
_BOUNDARY_CHARS = r"A-Za-z0-9_+#."


@lru_cache(maxsize=1)
def _load_taxonomy() -> dict[str, list[str]]:
    """Load and validate the canonical-skill -> aliases taxonomy."""
    with _TAXONOMY_PATH.open("r", encoding="utf-8") as handle:
        raw: Any = json.load(handle)

    if not isinstance(raw, dict) or not raw:
        raise ValueError("Skill taxonomy must be a non-empty JSON object")

    taxonomy: dict[str, list[str]] = {}
    for canonical, aliases in raw.items():
        if not isinstance(canonical, str) or not canonical.strip():
            raise ValueError("Canonical skill names must be non-empty strings")
        if not isinstance(aliases, list) or not all(
            isinstance(alias, str) and alias.strip() for alias in aliases
        ):
            raise ValueError(f"Aliases for {canonical!r} must be non-empty strings")
        # Include the canonical spelling so every canonical skill is searchable.
        values = {canonical.strip(), *(alias.strip() for alias in aliases)}
        taxonomy[canonical] = sorted(values, key=lambda value: (-len(value), value.casefold()))
    return taxonomy


@lru_cache(maxsize=1)
def _compiled_patterns() -> tuple[tuple[str, str, re.Pattern[str]], ...]:
    """Compile longest aliases first to avoid shorter partial alternatives."""
    patterns: list[tuple[str, str, re.Pattern[str]]] = []
    for canonical, aliases in _load_taxonomy().items():
        for alias in aliases:
            pattern = re.compile(
                rf"(?<![{_BOUNDARY_CHARS}]){re.escape(alias)}(?![{_BOUNDARY_CHARS}])",
                re.IGNORECASE,
            )
            patterns.append((canonical, alias, pattern))
    patterns.sort(key=lambda item: (-len(item[1]), item[0], item[1].casefold()))
    return tuple(patterns)


def extract_skills(text: str) -> dict[str, list[str]]:
    """Return sorted canonical skills and the raw aliases found in *text*.

    The raw alias list contains the exact spelling/case found in the input,
    deduplicated case-insensitively. Canonical skills are unique and sorted.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        return {"canonical_skills": [], "matched_aliases": []}

    canonical_skills: set[str] = set()
    raw_aliases: dict[str, str] = {}

    for canonical, _alias, pattern in _compiled_patterns():
        for match in pattern.finditer(text):
            canonical_skills.add(canonical)
            raw = match.group(0)
            raw_aliases.setdefault(raw.casefold(), raw)

    return {
        "canonical_skills": sorted(canonical_skills, key=str.casefold),
        "matched_aliases": sorted(raw_aliases.values(), key=str.casefold),
    }
