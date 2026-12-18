# Resonance Null  /  SecureDoc

**What survives a column deletion?** A two-column table with a single spanning header disappears when a user deletes the right column. The header and the left cell should survive. The pictures below show the editor after a real toolbar click and reload on the [reviewed revision](https://github.com/stolario/SecureDoc/commit/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd).

[Input](review/evidence/before.png) · [Original](review/evidence/original.png) · [With change](review/evidence/fixed.png) · [All twenty cases](review/CASES.md) · [Reproduce the study](review/README.md)

| Change | Cases | Local checks in Chrome | Source |
|---|---|---|---|
| RN-01 · Logical table coordinates | 01–08 | 8/8 | [patch](changes/RN-01.patch) |
| RN-02 · HTML round trips | 09–12 | 5/5 including a second-save check | [patch](changes/RN-02.patch) |
| RN-03 · Word import | 13–17 | 5/5 | [patch](changes/RN-03.patch) |
| RN-04 · Pasted formulas | 18–20 | 4/4 including a control | [patch](changes/RN-04.patch) |

## Evidence

We tested 411 rectangular partitions of grids from 1×1 to 3×3. Across 12,264 single edits per version, 7,956 results disagreed with the declared policy on the base version and zero differed on the proposed version. All 216 unmerged controls passed on both. These counts describe the generated suite. They cannot estimate how often users encounter an issue.

[Browser results](review/evidence/summary.json) · [SAT layouts](review/evidence/sat.json) · [Independent replay](review/independent.py) · [Lean model](review/Grid.lean) · [Kernel replay](review/evidence/secondary.json) · [Negative controls](review/evidence/mutations.json)

SAT enumerates inputs. Lean proves properties of an abstract grid. Chrome exercises the editor. Scope covers editing correctness only. The project is independent of the application maintainers. Resonance Null used OpenAI Codex for analysis, code, tests, formalization and writing.
