# Four Drill Providers and Five Fault Types

Covers `bgp-route-withdrawal`, `transit-gateway-failover`, `asymmetric-routing-drill`, and `route-flap-dampening` across `PRIMARY_LINK_DOWN`, `BGP_WITHDRAWAL`, `ROUTE_FLAP_STORM`, `ASYMMETRIC_PATH_SHIFT`, and `BLACKHOLE_ROUTE_LEAK`.

## Operational Reference

- Routing drill specifications live in `drills/*.yaml` and are checked against `schema/routing_drill.schema.json`.
- Default thresholds and allowlists live in `config/drill_defaults.json`.
- Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
