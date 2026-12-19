# Dataset Composition, Evaluation Slices & Versioning

## Frozen dataset composition

- **120** synthetic resume/job pairs.
- Four role families: AI/ML, Backend, Frontend, Data (30 pairs each).
- 32 hard negatives (**26.7%**, above the 20% minimum).
- Fresh-graduate and experienced profiles, plus short and long resume examples.
- All records are synthetic and contain no real candidate personal data.

## Evaluation slices

Report overall metrics and separate results by:

1. Role family: AI/ML, Backend, Frontend, Data.
2. Experience: fresh_graduate vs experienced.
3. Resume length: short vs long.
4. Relevance class: labels 0, 1, 2, 3.
5. Hard negatives: hard_negative=true vs false.

For ranking, report at minimum **NDCG@10** and **Recall@10**. Also report pairwise accuracy or precision/recall on the hard-negative slice. Include slice sample counts. Compare the hybrid ranker with a keyword-only baseline on exactly the same records.

## Versioning and holdout discipline

- Dataset version: **1.0.0**; treat it as a frozen holdout after review.
- SHA-256 is recorded in `data/evaluation/SHA256SUMS`. Verify it before each evaluation run.
- Never tune thresholds, weights, features, prompts, or hyperparameters against holdout labels. Use a separate development set.
- If the dataset must change, create a new version (e.g. 1.1.0), document why, regenerate the checksum, and retain the old version. Never silently overwrite a frozen version.
- Record evaluation code/configuration and model commit identifiers with every result.
- These are synthetic starter gold labels; obtain independent human review and adjudication before treating them as production ground truth.

## Verify checksum (Windows PowerShell)

Run from repository root:

```powershell
(Get-FileHash .\data\evaluation\golden_set.json -Algorithm SHA256).Hash.ToLower()
Get-Content .\data\evaluation\SHA256SUMS
```

The two SHA-256 values must match exactly.
