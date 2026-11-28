# Contributing

1. Add or update routing drill YAML files under `drills/*.yaml`.
2. Validate against `schema/routing_drill.schema.json` and `config/drill_defaults.json`.
3. Run `PYTHONPATH=src python3 -m drillctl.cli validate`, `PYTHONPATH=src python3 -m drillctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` before submitting a pull request.
