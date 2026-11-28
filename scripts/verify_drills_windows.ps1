$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "$PWD\src"
python -m drillctl.cli validate
python -m drillctl.cli run
python -m drillctl.cli compile
python scripts\doctor.py
python -m unittest discover -s tests -p "test_*.py" -v
