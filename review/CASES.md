# Twenty reproducible editor failures

Base [stolario/SecureDoc at 6195b3c](https://github.com/resonance-null-backend/SecureDoc/tree/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd). Numbers match the assertions in [cases.js](cases.js). These are behavior tests, with shared implementation causes. The severity of a lost cell and the severity of a noncanonical string are different.

## Table edits

[Commands in the original editor](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/editor-core.js#L1602-L1662) · [Button bindings](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/app.js#L1012-L1023)

The commands operate on the table that contains the caret. For a merged target, this patch chooses its first logical track for deletion, inserts right of its right edge, and inserts below its anchor row. A cell crossed by a new track expands. These are explicit policy decisions for review. Insertions at an edge leave the neighboring cells intact.

| ID | Input and action | Original result | Result with patch |
|---|---|---|---|
|01|Header H spans two columns above A and B. Delete B's column.|The table disappears.|H spans one column above A.|
|02|A B C above D E, with E spanning two columns. Delete B's column.|E disappears too.|E retains its content and occupies one column.|
|03|A spans two rows next to B above C. Delete C's column.|B survives and A is lost.|A survives across both rows.|
|04|A cell holds a second table X Y. Delete its outer neighbor.|Y disappears from the nested table.|Both X and Y survive.|
|05|Insert a column between A and B under a shared heading.|A blank header cell splits off from H.|H expands across all three columns.|
|06|Insert a row below the two-column heading.|Only one new cell is created.|Both columns are covered.|
|07|A spans two rows. Remove its second row with a third row below it.|A now extends into the former third row.|A contracts by one.|
|08|Remove the row where A starts a two-row span.|A is discarded with the row.|A moves to its remaining row at the original column.|

The editor used DOM child indices and descendant row queries. The patch snapshots each owned cell as a half-open rectangle before mutating the DOM. Only a singleton on the removed track disappears. Deleting a cell intentionally discards its own contents. A surviving cell keeps its identity. The tests compare the serialized and reloaded structure.

## Document round trips

[Rebuild and normalization](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/doc-html.js#L378-L526) · [Storage contract](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/doc-html.js#L16)

| ID | Original result | Correction |
|---|---|---|
|09|Text explicitly set back to Roboto Flex inside a Roboto Serif block reopens in Serif when an unstyled paragraph intervenes.|Carry the nearest effective font through detached subtrees.|
|10|Indentation between structural table tags reappears as three visible breaks before the table.|Ignore structural ASCII whitespace. Preserve text and line breaks inside cells.|
|11|A preformatted block loses its initial blank line during a round trip.|Compensate for the HTML parser consuming a leading newline when emitting a string.|
|12|Saving twice without editing produces different HTML for two identical nested style runs.|Revisit the new boundary between children when two parent spans merge.|

## Word import

[Importer](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/import.js#L156-L314) · [Import scope](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/DESIGN.md#L533-L545)

| ID | Original result | Correction |
|---|---|---|
|13|One run containing Left, drawing, Right becomes drawing, LeftRight.|Flush pending styled text at the position of each drawing.|
|14|First, blank, Last inside a cell become one line. Paragraph alignment disappears.|Use the paragraph renderer inside cells. The patch keeps separate paragraphs while flattening nested Word tables.|
|15|A row marked deleted in its row properties reappears as Old above New.|Apply the accepted-revisions policy at row level, including flattened nested tables.|
|16|An unsupported compatibility choice with a readable fallback produces an empty paragraph.|Select the first understood choice or the fallback before reading document structure.|
|17|A paragraph containing a tab and a nonbreaking space becomes an empty line.|Distinguish a zero-length run from significant whitespace.|

These examples use generated DOCX files and the real import entry point. The compatibility selector supports the declared base namespaces only. The patch does not implement full OOXML layout, style resolution or revision history.

## Plain-text math on paste

[Formula conversion](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/js/doc-html.js#L847-L903) · [Single-formula rule](https://github.com/resonance-null-backend/SecureDoc/blob/6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd/DESIGN.md#L453)

| ID | Original result | Correction |
|---|---|---|
|18|Two displayed formulas separated by prose lose the outermost delimiters.|Leave multiple formulas to the regular paste path.|
|19|Squaring the fraction 2/3 yields the text (2)/(3)², which evaluates to 2/9.|Group the quotient before converting the exponent. The resulting ((2)/(3))² evaluates to 4/9.|
|20|A Greek control word immediately followed by a letter subscript or digit remains literal.|End control words at nonletters while matching whole names.|

The converter remains intentionally limited. Nested TeX, complex macro expansion and arbitrary clipboard combinations are outside these tests.
