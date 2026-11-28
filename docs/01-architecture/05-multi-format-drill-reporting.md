# Multi-Format Drill Reporting

Covers per-provider JSON files, `transit-drills-matrix.csv`, `transit-drills-junit.xml`, `transit-drills-summary.txt`, and `transit-drills-audit-ledger.json`.

## Operational Reference

- Routing drill specifications live in `drills/*.yaml` and are checked against `schema/routing_drill.schema.json`.
- Default thresholds and allowlists live in `config/drill_defaults.json`.
- Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
