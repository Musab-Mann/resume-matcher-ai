"""Compare keyword baseline and hybrid ranker on the frozen golden set."""

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.ranking import HybridMatcher


DATASET = ROOT / "data" / "evaluation" / "golden_set.json"


def job_fingerprint(job):
    return (
        job["title"],
        tuple(sorted(job["must_have"])),
        tuple(sorted(job["prefers"])),
    )


def precision_at_5(ranked):
    top_five = ranked[:5]
    if not top_five:
        return 0.0
    relevant = sum(item["relevance_label"] >= 2 for item in top_five)
    return relevant / 5


def ndcg_at_10(ranked):
    import math

    top_ten = ranked[:10]

    def dcg(items):
        return sum(
            (2 ** item["relevance_label"] - 1) / math.log2(index + 2)
            for index, item in enumerate(items)
        )

    ideal = sorted(
        ranked,
        key=lambda item: item["relevance_label"],
        reverse=True,
    )[:10]

    ideal_dcg = dcg(ideal)
    return dcg(top_ten) / ideal_dcg if ideal_dcg else 0.0


def keyword_score(job, resume):
    required = {
        skill.casefold()
        for skill in job["must_have"]
    }

    text = resume["text"].casefold()
    matched = sum(skill in text for skill in required)

    return matched / len(required) if required else 0.0


def evaluate(records, score_function):
    groups = defaultdict(list)

    for record in records:
        groups[job_fingerprint(record["job"])].append(record)

    precision_scores = []
    ndcg_scores = []

    for group_records in groups.values():
        ranked = sorted(
            group_records,
            key=lambda record: score_function(record),
            reverse=True,
        )

        precision_scores.append(precision_at_5(ranked))
        ndcg_scores.append(ndcg_at_10(ranked))

    return {
        "job_groups": len(groups),
        "precision_at_5": sum(precision_scores) / len(precision_scores),
        "ndcg_at_10": sum(ndcg_scores) / len(ndcg_scores),
    }


def main():
    with DATASET.open("r", encoding="utf-8") as handle:
        dataset = json.load(handle)

    records = dataset["records"]
    matcher = HybridMatcher()

    baseline = evaluate(
        records,
        lambda record: keyword_score(record["job"], record["resume"]),
    )

    hybrid = evaluate(
        records,
        lambda record: matcher.score(
            record["job"], record["resume"]
        )["score"],
    )

    print("Frozen Golden Evaluation Set")
    print("Records:", len(records))
    print()
    print("Macro-average results across job groups:")
    print()
    print("Keyword Baseline:", json.dumps(baseline, indent=2))
    print()
    print("Hybrid Ranker:", json.dumps(hybrid, indent=2))


if __name__ == "__main__":
    main()
