# Week 3 Task 1 — Hybrid Ranker Benchmark

## Evaluation Dataset

- Dataset: Frozen Golden Evaluation Set
- Total candidate-job pairs: 120
- Job groups: 4
- Relevance labels: 0–3
- Evaluation set was not modified or used for weight tuning.

## Ranking Methods

### Keyword Baseline
Ranks candidates using the fraction of required job skills found through case-insensitive substring matching in resume text.

### Hybrid Ranker
Uses the configured weighted combination of:
- Mandatory skill coverage: 55%
- Preferred skill coverage: 20%
- TF-IDF cosine similarity: 15%
- Experience alignment: 10%

Mandatory skill coverage below 50% triggers a maximum final score of 55.

## Evaluation Metrics

- Precision@5: Fraction of the top five candidates with relevance label >= 2.
- NDCG@10: Normalized discounted cumulative gain using graded relevance labels 0–3 and gain = 2^relevance - 1.
- Results are macro-averaged across the four job groups.

## Actual Results

| Metric | Keyword Baseline | Hybrid Ranker |
|---|---:|---:|
| Precision@5 | 1.0000 | 1.0000 |
| NDCG@10 | 0.900399 | 0.881355 |

## Interpretation

Both methods achieved 1.0000 Precision@5.

The keyword baseline achieved a higher NDCG@10 than the hybrid ranker on this evaluation run. Therefore, the hybrid ranker has not demonstrated an improvement over the baseline on this frozen dataset.

These results are reported without changing ranking weights to optimize against the holdout set.

## Limitations

- The evaluation contains synthetic candidate profiles.
- The keyword baseline uses simple substring matching.
- Experience alignment remains neutral when explicit experience-year requirements and candidate experience values are unavailable.
- Results should not be generalized to real-world hiring data without further evaluation.
