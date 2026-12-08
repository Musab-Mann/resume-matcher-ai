
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


SKILL_VARIANTS = {
    "Python": ["Python", "python ", "PYTHON"],
    "JavaScript": ["JavaScript", "javascript", " JS "],
    "Node.js": ["Node.js", "NodeJS", "node.js "],
    "React": ["React", "react ", "REACT"],
    "SQL": ["SQL", "sql ", "Sql"],
    "Machine Learning": ["Machine Learning", "machine learning", "ML"],
    "Deep Learning": ["Deep Learning", "deep learning", "DL"],
    "FastAPI": ["FastAPI", "fastapi ", "FASTAPI"],
    "Django": ["Django", "django "],
    "Java": ["Java", "java "],
    "C++": ["C++", "c++ "],
    "Git": ["Git", "git "],
    "Docker": ["Docker", "docker "],
    "AWS": ["AWS", "aws "],
    "Pandas": ["Pandas", "pandas "],
    "NumPy": ["NumPy", "numpy "],
    "TensorFlow": ["TensorFlow", "tensorflow "],
    "PyTorch": ["PyTorch", "pytorch "],
    "HTML": ["HTML", "html "],
    "CSS": ["CSS", "css "]
}

CITIES = [
    "Islamabad",
    "Rawalpindi",
    "Lahore",
    "Karachi",
    "Peshawar",
    "Faisalabad",
    "Multan",
    "Quetta",
    "Sialkot",
    "Hyderabad"
]

JOB_TITLES = [
    "Python Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Machine Learning Engineer",
    "Data Scientist",
    "AI Engineer",
    "Software Engineer",
    "Data Analyst",
    "DevOps Engineer"
]


def normalize_skill(skill):
    cleaned = skill.strip().lower()

    aliases = {
        "nodejs": "node.js",
        "js": "javascript",
        "ml": "machine learning",
        "dl": "deep learning"
    }

    return aliases.get(cleaned, cleaned)


def write_jsonl(file_path, records):
    with open(file_path, "w", encoding="utf-8", newline="\n") as file:
        for record in records:
            line = json.dumps(
                record,
                sort_keys=True,
                ensure_ascii=False
            )
            file.write(line + "\n")


def generate_dataset(output_dir="data/synthetic", seed=42):
    rng = random.Random(seed)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    skill_names = list(SKILL_VARIANTS.keys())

    # Generate 300 synthetic candidates
    candidates = []

    for i in range(300):
        if i < 60:
            years_exp = 0
        else:
            years_exp = rng.randint(1, 15)

        if years_exp == 0:
            skill_count = rng.randint(1, 4)
        else:
            skill_count = rng.randint(2, 8)

        selected_skills = rng.sample(
            skill_names,
            skill_count
        )

        raw_skills = [
            rng.choice(SKILL_VARIANTS[skill])
            for skill in selected_skills
        ]

        resume_text = (
            f"Software professional with {years_exp} years "
            f"of experience. Skills include: "
            f"{', '.join(raw_skills)}."
        )

        candidates.append({
            "candidate_id": f"C{i + 1:03d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text
        })

    # Generate 60 job postings
    jobs = []

    base_date = datetime(2026, 1, 1, tzinfo=timezone.utc)

    for i in range(60):
        selected_required = rng.sample(
            skill_names,
            rng.randint(3, 5)
        )

        remaining_skills = [
            skill for skill in skill_names
            if skill not in selected_required
        ]

        preferred_count = rng.randint(1, 3)

        preferred = rng.sample(
            remaining_skills,
            preferred_count
        )

        created_at = base_date - timedelta(
            days=rng.randint(1, 14)
        )

        jobs.append({
            "job_id": f"J{i + 1:03d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": selected_required,
            "preferred_skills": preferred,
            "created_at": created_at.isoformat()
        })

    # Generate 1,200 application outcomes
    outcomes = []

    all_pairs = [
        (candidate, job)
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(all_pairs, 1200)

    for candidate, job in selected_pairs:
        candidate_skills = {
            normalize_skill(skill)
            for skill in candidate["raw_skills"]
        }

        required_skills = {
            normalize_skill(skill)
            for skill in job["required_skills"]
        }

        preferred_skills = {
            normalize_skill(skill)
            for skill in job["preferred_skills"]
        }

        required_matches = len(
            candidate_skills & required_skills
        )

        preferred_matches = len(
            candidate_skills & preferred_skills
        )

        score = (
            0.10
            + 0.20 * required_matches
            + 0.08 * preferred_matches
            + min(candidate["years_exp"], 5) * 0.025
        )

        shortlist_probability = min(score, 0.90)

        shortlisted = int(
            rng.random() < shortlist_probability
        )

        applied_at = base_date + timedelta(
            days=rng.randint(0, 179),
            hours=rng.randint(0, 23),
            minutes=rng.randint(0, 59)
        )

        outcomes.append({
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied_at.isoformat(),
            "shortlisted": shortlisted
        })

    outcomes.sort(
        key=lambda item: (
            item["applied_at"],
            item["candidate_id"],
            item["job_id"]
        )
    )

    # Save all datasets
    write_jsonl(
        output_path / "candidates.jsonl",
        candidates
    )

    write_jsonl(
        output_path / "jobs.jsonl",
        jobs
    )

    write_jsonl(
        output_path / "outcomes.jsonl",
        outcomes
    )

    print("Dataset generation completed successfully!")
    print(f"Candidates: {len(candidates)}")
    print(f"Jobs: {len(jobs)}")
    print(f"Application outcomes: {len(outcomes)}")
    print(f"Output directory: {output_path.resolve()}")

    return candidates, jobs, outcomes


if __name__ == "__main__":
    generate_dataset()
