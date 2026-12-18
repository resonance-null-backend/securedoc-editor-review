[![Resonance Null Ø / SecureDoc](https://raw.githubusercontent.com/resonance-null-backend/audits/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/assets/cover-en.png)](https://github.com/resonance-null-backend/audits/blob/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/README.md)

[**Українською**](https://github.com/resonance-null-backend/audits/blob/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/README.uk.md) · [28-page audit](https://github.com/resonance-null-backend/audits/blob/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/booklets/securedoc-en.pdf) · [Український PDF](https://github.com/resonance-null-backend/audits/blob/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/booklets/securedoc-uk.pdf) · [All test files](https://github.com/resonance-null-backend/audits/blob/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/evidence/securedoc-evidence.zip?raw=1)

**19 December 2026** · [Four proposed changes](https://github.com/resonance-null-backend/audits/blob/323564a74a35e0fcb5880254310248917abecd25/securedoc/2026-12-19/README.md) closed unmerged in SecureDoc. We preserved all four commits and [replayed the suite](history/replay-d972e9a.json) after the [base history changed](history/tree-and-timeline.json). [Twenty separate test PRs](history/pull-requests.json) in this repository document the examples. They share four implementation changes.

# Resonance Null  /  SecureDoc

**What survives a column deletion?** A two-column table with a single spanning header disappears when a user deletes the right column. The header and the left cell should survive. The linked screenshots show the editor before and after a real toolbar click and reload on the [reviewed revision](https://github.com/resonance-null-backend/SecureDoc/commit/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd).

[Input](review/evidence/before.png) · [Original](review/evidence/original.png) · [With change](review/evidence/fixed.png) · [All twenty cases](review/CASES.md) · [Reproduce the study](review/README.md)

| Change | Cases | Local checks in Chrome | Source |
|---|---|---|---|
| RN-01 · Logical table coordinates | 01–08 | 8/8 | [SecureDoc #1](https://github.com/stolario/SecureDoc/pull/1) · [patch](changes/RN-01.patch) |
| RN-02 · HTML round trips | 09–12 | 5/5 including a second-save check | [SecureDoc #2](https://github.com/stolario/SecureDoc/pull/2) · [patch](changes/RN-02.patch) |
| RN-03 · Word import | 13–17 | 5/5 | [SecureDoc #3](https://github.com/stolario/SecureDoc/pull/3) · [patch](changes/RN-03.patch) |
| RN-04 · Pasted formulas | 18–20 | 4/4 including a control | [SecureDoc #4](https://github.com/stolario/SecureDoc/pull/4) · [patch](changes/RN-04.patch) |

## Evidence

We tested 411 rectangular partitions of grids from 1×1 to 3×3. Across 12,264 single edits per version, 7,956 results disagreed with the declared policy on the base version and zero differed on the proposed version. All 216 unmerged controls passed on both. These counts describe the generated suite. They cannot estimate how often users encounter an issue.

[Browser results](review/evidence/summary.json) · [SAT layouts](review/evidence/sat.json) · [Independent replay](review/independent.py) · [Lean model](review/Grid.lean) · [Kernel replay](review/evidence/secondary.json) · [Negative controls](review/evidence/mutations.json)

SAT enumerates inputs. Lean proves properties of an abstract grid. Chrome exercises the editor. Scope covers editing correctness only. The project is independent of the application maintainers. Resonance Null used OpenAI Codex for analysis, code, tests, formalization and writing.
