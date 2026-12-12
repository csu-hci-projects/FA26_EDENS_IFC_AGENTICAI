# Classification alignment review

Project corrected is the finalized classification ground truth. Cohen kappa compares Reese with that reference, not the original PI ratings. This measures agreement with a finalized reference, not independent inter-annotator reliability. The project uses the shared workbook column names and category labels, with the explicit corrections from changes.docx. Only main Cases records are imported; Random 20 calibration records are excluded. Original workbooks and source ratings remain unchanged.

## Findings

- 120 reference-paired CVEs; 31 have differing labels in the supplied workbooks, comprising 55 differing field values. The current kappa uses Project corrected instead of the supplied PI values.
- Notes differ on 120 paired CVEs. The changes document describes revisions to a different version; its list is not the complete Reese versus R20 comparison.
- 17 documented code corrections were applied or confirmed in the project view. 20 CVEs still differ from Reese after those corrections.
- Random 20 Cases_set1 is excluded as a separate PI calibration exercise. Duplicate conflicts among main project cases: 0.
- The README sheets agree. The code lists agree. The URL Parameter definition differs: the supplied R20 file contains the longer wording about a victim link and using HTTP/network request input elsewhere in a request. Reese contains the shorter wording. This is the reverse of the changes document's attribution. The project follows the actual supplied R20 definition.
- The existing project import already contained the 17 documented code fixes. 17 prior note texts were retained separately with their old source identifiers because the change document does not include replacement note text. They are explicitly unverified against the supplied file.
- Import warnings: 0; conflicting descriptions or project names: 0; missing paired coded values: 0. The detailed CSV lists all label discrepancies, including those outside the change table.

## Files

classification-discrepancies.csv lists Reese, supplied PI main Cases, and corrected project values. classification-corrections.csv records each main Cases change. library.json drives the researcher view. Historical pre-alignment backups preserve the earlier imports but are not used by the project.

No CVE reference URLs were re-investigated. This review checks agreement and consistency of supplied classifications; it does not independently establish which research judgment is correct. Participant scenarios, recommendations, scoring, and existing sessions were preserved.
