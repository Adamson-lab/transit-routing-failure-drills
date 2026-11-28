# Drill Classification Tags

Explains `critical_transit`, `nonprod_transit`, `failover_required`, `sinkhole_guard_expected`, `zero_blackhole`, and `convergence_loss_sla_met`.

## Operational Reference

- Routing drill specifications live in `drills/*.yaml` and are checked against `schema/routing_drill.schema.json`.
- Default thresholds and allowlists live in `config/drill_defaults.json`.
- Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
