# SecureDoc · Editor correctness review

Target [stolario/SecureDoc at 6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd](https://github.com/resonance-null-backend/SecureDoc/tree/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd). This is a local patch proposal with reproducible browser tests. Resonance Null conducted this review. OpenAI Codex prepared the analysis, code and tests. No maintainer approval, upstream change or security assessment is implied.

## Start with a two-column table

Paste this rendered table into a new document or use the automated fixture. Place the caret in B and press the toolbar button labelled −col.

```html
<table>
  <tr><th colspan="2">H</th></tr>
  <tr><td>A</td><td>B</td></tr>
</table>
```

[The deletion branch](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/editor-core.js#L1648-L1660) uses the number of children of the first row as the width. H is one DOM child occupying two columns, so the original removes the entire table. This loses A and H. The patched editor keeps them through serialization and reload. The reproduction works through both Editor.load and a synthetic HTML paste event followed by a real toolbar click. The test does not use a system clipboard.

[Input](evidence/before.png) · [Original](evidence/original.png) · [Patched](evidence/fixed.png) · [Twenty cases and contracts](CASES.md) · [Candidate patch](securedoc.patch) · [Machine-readable results](evidence/summary.json)

## Paired results

Both sides use the same test programs, inputs, assertions and Chrome build. The only application files changed are js/editor-core.js, js/doc-html.js and js/import.js.

| Measurement | Original | Patched |
|---|---:|---:|
| Failing selected cases | 20 / 20 | 0 / 20 |
| Failed table operations across the bounded grid | 7,956 / 12,264 | 0 / 12,264 |
| Subset with a single-slot target and toolbar operation | 2,806 / 4,384 | 0 / 4,384 |
| Subset with ordinary unmerged layouts | 0 / 216 | 0 / 216 |
| Passing unchanged controls | 15 / 15 | 15 / 15 |

The rows overlap. These are counts of generated test outcomes, not rates in user traffic or counts of independent root causes. Six DOCX files passed through the actual Import file input on both versions. Five exhibited the targeted differences, one preserved the same output. There are also ten post-patch checks for grouping, nesting, ordering, normalized cell typography and the 100-slot persistence limit. See [original](evidence/original.json), [patched](evidence/fixed.json) and [Word UI](evidence/word-ui.json).

## Four cross-checks

1. **Browser.** For every nonempty grid with width and height independently ranging from one to three, tilings.js recursively covers the first free slot with each possible rectangle. It selects every physical cell in turn. It runs both insertion directions for each axis and deletion on each axis through Editor methods, then serializes, reloads and compares a full row-by-row encoding of text labels and spans. Only the focused reproductions click actual toolbar buttons. The oracle edits a matrix of labels independently of the editor. Its insertion rules and the policy for a caret in a merged cell are specified in CASES.md.
2. **SAT.** cover.py gives each candidate rectangle one variable and requires each slot to be covered exactly once. It checks every returned cover, blocks that model and runs CaDiCaL until UNSAT for each shape. No complete exact cover can strictly contain another. The replay compares the full sorted layout lists from both generators, including the 322 layouts of a 3×3 grid. The nine shapes yield 411 layouts with 2,044 selected cells. The six operations yield 12,264 tests per version. SAT checks the input domain. A separate certified UNSAT proof trace is outside this package.
3. **Formal model.** Grid.lean treats a labelled cell as the product of half-open intervals. At index k the surviving slot x refers to its old position x if x < k and x + 1 otherwise. The theorem same_label establishes exactly this membership equivalence for every label. The theorem cut_tiling preserves unique coverage for any finite dimensions. Other lemmas describe disappearing cells, surviving anchors, insertion and deletion. Empty spans represent removed cells. The stronger exact_cut also excludes cells outside the grid. The insertion theorem insert_tiling establishes unique coverage inside the enlarged grid when fresh unit cells fill only the gaps. The arguments concern abstract rectangles. The browser comparison is the link to the JavaScript implementation. This is not a formal verification of the DOM or the whole app.

4. **Independent checks.** [The Python replay](independent.py) enumerates 4,381 adjacency masks across the nine shapes, accepts only rectangular components and deduplicates labelled layouts. It reconstructs 12,264 results per version using interval endpoints. The [full comparison](evidence/independent.json) checks each verdict against the saved browser traces, including the absence of a table. [Two deliberately incorrect inequalities](evidence/mutations.json) each stop Lean at their intended theorem. These negative controls measure the sensitivity of the proofs to those changes.

## Reproduce from a local checkout

Clone [the preserved branch](https://github.com/resonance-null-backend/SecureDoc/tree/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd) or use a checkout containing 6195b3c or d972e9a. The runner accepts only the recorded tree. It prefers the original revision when both exist. The replay extracts the needed tracked files to temporary folders from the Git object database, applies the patch to one copy and verifies byte-for-byte restoration after reversing it. It writes only a new results directory and temporary files. Browser contexts run offline. No external service or proprietary Lab code is required. Review the patch in a clean checkout before adopting it.

Tested on Linux x86-64 with Python 3.13, Chrome 159.0.8154.58, Git, Lean 4.36.0, CaDiCaL 2.1.2 and the versions in requirements.txt. Have the browser, Lean and CaDiCaL installed. The two pip dependencies may be installed in an isolated environment before going offline.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B replay.py /path/to/SecureDoc new-results
```

The runner accepts LEAN, LEAN_ALT and CADICAL executable paths. The optional second toolchain used here was 4.37.0-rc2. Independent replay requires matching lean, leanexport, leanchecker and nanoda_bin in PATH. Run the following separately in this folder with the 4.37.0-rc2 tools.

```sh
python3 -B secondary.py > new-secondary.json
```

The secondary run checks the exported theorem names, bodies and axiom set before handing the export to Nanoda. Only propext, Classical.choice and Quot.sound are allowed. The Lean kernel also replays Grid with fresh imports. Nanoda's declaration count includes dependencies. The optional Lean4Lean binary available during this review could not read either local olean format, so no result is claimed from that tool.

## Limits and review choices

The matrix is exhaustive for fully tiled rectangular grids through 3×3, valid positive spans, and the specified single-edit policy. Its coverage excludes arbitrary malformed/ragged tables, long edit histories and CSS layout. The proposed editor declines overlapping spans and refuses an expansion beyond the persisted span cap. It currently gives no new UI warning for such a refusal. Confirm merge behavior, Word compatibility policy and the desired formula fallback with the maintainer. The DOCX probes use generated fixtures. Browser coverage is Chrome on Linux. No claims are made about other engines, native desktop clipboard behavior, the encrypted container, or release readiness.

[HTML table model](https://html.spec.whatwg.org/multipage/tables.html#table-model) · [Open XML tracked deletions](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.wordprocessing.deleted)
