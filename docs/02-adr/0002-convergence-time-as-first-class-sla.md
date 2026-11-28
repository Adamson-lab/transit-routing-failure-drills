# ADR 0002: Convergence Time as First-Class SLA

Fails drills when `simulated_convergence_ms` exceeds `max_convergence_ms` during required failover.

## Operational Reference

- Routing drill specifications live in `drills/*.yaml` and are checked against `schema/routing_drill.schema.json`.
- Default thresholds and allowlists live in `config/drill_defaults.json`.
- Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
