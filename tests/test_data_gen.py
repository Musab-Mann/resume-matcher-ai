
import json
from pathlib import Path

from matcher.data_gen import generate_dataset


def test_dataset_counts(tmp_path):
    output_dir = tmp_path / "synthetic"

    candidates, jobs, outcomes = generate_dataset(
        output_dir=output_dir,
        seed=42
    )

    assert len(candidates) == 300
    assert len(jobs) == 60
    assert len(outcomes) == 1200

    assert len(list(output_dir.glob("*.jsonl"))) == 3


def test_same_seed_produces_identical_files(tmp_path):
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"

    generate_dataset(first_dir, seed=42)
    generate_dataset(second_dir, seed=42)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "outcomes.jsonl"
    ]

    for filename in filenames:
        first_bytes = (first_dir / filename).read_bytes()
        second_bytes = (second_dir / filename).read_bytes()

        assert first_bytes == second_bytes


def test_outcome_values_are_valid(tmp_path):
    output_dir = tmp_path / "synthetic"

    generate_dataset(output_dir, seed=42)

    with open(
        output_dir / "outcomes.jsonl",
        encoding="utf-8"
    ) as file:
        outcomes = [
            json.loads(line)
            for line in file
        ]

    for outcome in outcomes:
        assert outcome["shortlisted"] in (0, 1)
        assert outcome["candidate_id"].startswith("C")
        assert outcome["job_id"].startswith("J")


def test_outcomes_cover_six_months(tmp_path):
    output_dir = tmp_path / "synthetic"

    generate_dataset(output_dir, seed=42)

    with open(
        output_dir / "outcomes.jsonl",
        encoding="utf-8"
    ) as file:
        dates = [
            json.loads(line)["applied_at"]
            for line in file
        ]

    from datetime import datetime

    timestamps = [
        datetime.fromisoformat(value)
        for value in dates
    ]

    assert (max(timestamps) - min(timestamps)).days >= 150
