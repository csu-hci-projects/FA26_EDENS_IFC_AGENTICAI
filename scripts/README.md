# Maintenance tools

Run these from the repository root. Normal app development only needs `python3 run.py`; none of these scripts needs to run at startup.

| Script | Purpose |
| --- | --- |
| `import_annotations.py` | Read source Excel workbooks into the private annotation library; requires `openpyxl`. Do not rerun merely to start the app. |
| `align_classifications.py` | Read Reese, R20, and the changes DOCX; preserve supplied ratings, apply documented fixes to a separate project view, and write private discrepancy reports. Requires `openpyxl` and `python-docx`. |
| `finalize_study_classifications.py` | Publish Project corrected as classification ground truth, compare Reese to it for kappa, and synchronize the twelve selected participant cases and methodology table. Run after classification alignment. |
| `create_demo_materials.py` | Rebuild synthetic practice/demo fixtures used by tests and demo mode. Does not build the selected CVEs. |
| `collect_qbit_evidence.py` | Collect upstream evidence for the qBit Manage worked example. Requires network access. |
| `prepare_study.py` | Initialize preparation templates and check evidence/review-packet hashes. Does not activate trial materials. |

Selected scenario files and their construction script remain in `data/private/`. Existing private preparation folders contain research provenance; they are retained even though the runtime does not load them. Earlier workflow notes are in `docs/archive/study-preparation.md` and are historical.
