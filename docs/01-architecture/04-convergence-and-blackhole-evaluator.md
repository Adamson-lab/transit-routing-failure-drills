# Convergence and Blackhole Evaluator

Details how `src/drillctl/evaluator.py` evaluates `failover_expected`, `failover_succeeded`, `blackhole_detected`, `max_convergence_ms`, and `max_loss_pct`.

## Operational Reference

- Routing drill specifications live in `drills/*.yaml` and are checked against `schema/routing_drill.schema.json`.
- Default thresholds and allowlists live in `config/drill_defaults.json`.
- Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
