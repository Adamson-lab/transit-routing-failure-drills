# Transit Routing Failure Drills Overview

Explains how declarative routing failure scenarios in `drills/*.yaml` are validated, evaluated for failover convergence and packet loss, exported as JSON/CSV/JUnit/TXT reports, and chained into a SHA-256 ledger.

## Operational Reference

- Routing drill specifications live in `drills/*.yaml` and are checked against `schema/routing_drill.schema.json`.
- Default thresholds and allowlists live in `config/drill_defaults.json`.
- Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
