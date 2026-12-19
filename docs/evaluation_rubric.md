# Golden Evaluation Set: 4-Tier Relevance Rubric

**Version:** 1.0.0  
**Status:** Frozen labeling specification  
**Scale:** Ordinal relevance labels from 0 to 3

| Label | Name | Boundary rule |
|---|---|---|
| **3** | Ideal shortlist | Meets every must-have requirement and has direct evidence of the core workflow in a substantial project, internship, or job. Preferred skills strengthen the case but are not mandatory. |
| **2** | Strong match | Meets most must-haves and demonstrates hands-on transferable work. One core tool/framework may be missing if ramp-up is realistic; no critical capability gap. |
| **1** | Adjacent / stretch | Has related fundamentals, coursework, or adjacent tools, but lacks evidence for multiple must-haves or the role's central workflow. Would need meaningful training. |
| **0** | Hard negative / mismatch | Lacks the central role capability or core stack. A similar job title alone never earns relevance; incompatible technology experience belongs here. |

## Reviewer decision rules

1. Judge only evidence explicitly present in the resume; do not infer skills from titles or presumed experience.
2. Compare against the job's `must_have` list first. Preferred skills cannot compensate for a missing central capability.
3. A missing single framework can still receive **2** when the candidate has strong evidence with a directly transferable framework (e.g. Flask/Django for a Python API role).
4. Use **1** when foundations are present but the central workflow is absent (e.g. Python data analysis for a backend API role).
5. Use **0** when the core stack/capability is absent (e.g. Java Spring Boot for a Python backend role).
6. For fresh graduates, substantial course or personal projects count as evidence; coursework-only familiarity without a working artifact is not production experience.
7. Resume length and experience band are evaluation slices, not direct relevance bonuses or penalties.

## Inter-rater consistency protocol (target: >=85% exact agreement)

- Two reviewers independently label a blinded calibration batch of at least 20 pairs.
- Exact agreement = matching labels / pairs reviewed * 100. Target **>=85%**.
- Report a 4x4 confusion matrix; optionally report weighted Cohen's kappa.
- If agreement is below 85%, discuss disagreements using these rules, clarify examples, then independently label a fresh calibration batch.
- Double-label at least 20% of the final set (minimum 24 pairs); adjudicate disagreements with a third reviewer or documented consensus.
- Do not claim 85% has been empirically achieved until independent human reviewers complete the protocol. These are synthetic starter labels and require human review before production use.

## Examples

- **3:** Python + FastAPI + SQL + pytest + deployed REST API for a junior Python backend role.
- **2:** Python + SQL + Flask/Django CRUD project, missing FastAPI but demonstrating transferable backend work.
- **1:** Python + pandas/NumPy analysis projects, but no backend framework or API experience.
- **0:** Backend title with Java Spring Boot + Oracle and no Python backend evidence.
