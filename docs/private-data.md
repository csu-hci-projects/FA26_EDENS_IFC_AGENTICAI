# Local annotation data

The source XLSX workbooks remain unchanged in their original location. The application reads an imported copy at `data/annotations/library.json`. Its raw observations preserve annotator identity, workbook, worksheet, Excel row, original values, notes, and workbook SHA-256 fingerprints. SHA-256 detects differences when compared to a trusted fingerprint; it is not a write lock.

## Access on this Mac

`data/annotations/` and `data/private/` are ignored by Git and have owner-only directory permissions (700). The imported JSON and the research access key use owner read/write permissions (600). `data/private/originals/` is an owner-only location for workbook copies if you want them inside the project folder. Files left outside these directories retain their existing permissions.

The current arrangement is local access for Reese only. It does not grant the PI access. Other ordinary macOS accounts cannot traverse these protected directories under the current POSIX permissions. People or programs using Reese's login, and system administrators, can still access or change the files. The app offers no annotation-editing endpoint. This is not an immutable archive or a substitute for encrypted storage and backups.

Git ignore rules prevent accidental normal staging of untracked files. They are not encryption or an access-control mechanism, can be overridden with `git add -f`, and do not protect files already committed. The private files are currently untracked. Do not commit the JSON, original workbooks, access key, or private exports. Recheck permissions if moving files, changing ACLs, or using a synchronization service.

## Open the researcher view

From the repository root:

```sh
python3 -m backend.server --research
```

Open http://127.0.0.1:8000/research. Read `data/private/research-access.key` locally and paste only its first line into the unlock field. The server trims surrounding whitespace on that line and ignores later lines, so notes in the file do not become part of the password. Do not share the key. The key is sent in an Authorization header, never a URL, and is not saved in browser storage. Refresh or use **Lock review** to clear the displayed library. The server never exposes the key file or source workbooks. The read-only data endpoint requires the key and is disabled unless the server was started with `--research`. After changing server code or the key file, stop the existing server, restart it, and reload the browser page.

The server binds to loopback and should not be forwarded, tunneled, or publicly deployed. A browser or process that already obtained data can retain its own copy; locking the view does not revoke such copies. Other applications running as your account can read the local key. Authentication and local permissions serve different purposes.

## Refresh the imported data

For alignment with the changes document, run `scripts/align_classifications.py`
with `--changes /path/to/changes.docx --reese /path/to/reese-set2.xlsx --pi /path/to/pi-with-R20.xlsx`.
This preserves unrelated imports, backs up the existing library, and displays a
separate corrected project column. Project corrected is the finalized classification
ground truth; kappa compares Reese with that reference. Original Reese–PI metrics
remain available separately in source_agreement. Re-running the plain importer replaces this
derived alignment, so use the alignment command for subsequent refreshes.
Private `classification-review.md`, `classification-discrepancies.csv`, and
`classification-corrections.csv` explain the differences and corrections.
Prior revised notes are retained with old source identifiers and explicitly
marked as unverified against the supplied workbook. They are not new source notes.

Use Python with `openpyxl` installed; it is needed only for import, not to run the app:

```sh
python3 scripts/import_annotations.py \
  --reese /path/to/reese-set2.xlsx \
  --pi /path/to/pi-with-R20.xlsx
```

The importer opens workbooks read-only and checks their hashes before and after extraction. It imports only the main `Cases` sheet and reads the shared Codebook. Other sheets with a `cve_id` header are excluded as separate calibration exercises. It skips the descriptive help row and empty rows, validates labels against each workbook's codebook, and fails on formula-bearing case records rather than trusting cached calculations. It writes the derived library with restrictive permissions. Original files are never rewritten. The openpyxl warning about unsupported validation extensions is harmless during read-only extraction because no workbook is saved.

The finalized reference uses Reese set 2 and the PI main Cases: 120 paired unique CVEs. Any retained unpaired Reese set 1 records are excluded from finalized-reference kappa and the twelve selected cases. Its `Random 20 Cases_set1` sheet is a separate coding calibration exercise with the PI and is excluded from the project library, provenance, corrections, and agreement calculations. The workbook column names and Codebook remain the classification reference. Project corrected supplies classification ground truth.

Per-field nominal Cohen's kappa compares Reese to Project corrected using complete paired labels on unique CVE IDs. Only surrounding whitespace is trimmed. Unknown and Unclear are categories, not missing data. Duplicate conflicts are excluded per affected field, with counts reported. Empty comparisons or expected agreement of one produce an undefined kappa, not zero. The view reports eight separate field scores, not a pooled or averaged kappa. The eight field comparisons share CVEs and are not independent observations.

CVE coding supplies the benchmark and review materials. The selected twelve participant trials now load from `data/private/selected_cases.json`, with authored deployment contexts, rubrics, and prepared trails. See [current setup](selected-scenarios.md). Original coding is preserved separately from these scenario answers.
