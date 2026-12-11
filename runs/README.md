# run logs

start with the [readme](../README.md). these files are evidence for its measured figures, not a tutorial.

two measured runs so far (2026-12-13): `fixture-hello-world-20261213-r1` (pass) and `fixture-paired-20261213-r1` (base-fail qualification). each run writes a folder under `runs/<run>/` with `manifest.json`, per-task `api.jsonl` and `report.json`, and `summary.json`. the ledger lives at `runs/ledger/calls.jsonl` and `runs/ledger/tasks.jsonl`. unknown is null, never zero.
