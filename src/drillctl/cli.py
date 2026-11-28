import argparse
import csv
import json
from pathlib import Path
import sys
from typing import Any

from drillctl.evaluator import evaluate_all_drills
from ledger.drill_chain import DrillAuditLedger

ALLOWED_PROVIDERS = {
    "bgp-route-withdrawal",
    "transit-gateway-failover",
    "asymmetric-routing-drill",
    "route-flap-dampening",
}
ALLOWED_FAULT_TYPES = {
    "PRIMARY_LINK_DOWN",
    "BGP_WITHDRAWAL",
    "ROUTE_FLAP_STORM",
    "ASYMMETRIC_PATH_SHIFT",
    "BLACKHOLE_ROUTE_LEAK",
}
ALLOWED_ENVIRONMENTS = {"prod", "staging", "dev", "shared-services", "wan-core"}

REQUIRED_KEYS = {
    "drill_id",
    "provider",
    "environment",
    "fault_type",
    "prefix_cidr",
    "local_asn",
    "peer_asn",
    "failover_expected",
    "max_convergence_ms",
    "simulated_convergence_ms",
    "max_loss_pct",
    "simulated_loss_pct",
    "failover_succeeded",
    "blackhole_detected",
    "owner_team",
}


def parse_flat_yaml(text: str) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip().strip('"').strip("'")
        if val.lower() == "true":
            parsed[key] = True
        elif val.lower() == "false":
            parsed[key] = False
        else:
            try:
                parsed[key] = int(val)
            except ValueError:
                try:
                    parsed[key] = float(val)
                except ValueError:
                    parsed[key] = val
    return parsed


def validate_routing_drill(spec: dict[str, Any]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    missing = sorted(REQUIRED_KEYS - set(spec.keys()))
    if missing:
        errors.append(f"missing required keys: {', '.join(missing)}")
        return False, errors

    extra = sorted(set(spec.keys()) - REQUIRED_KEYS)
    if extra:
        errors.append(f"unexpected keys: {', '.join(extra)}")

    if len(str(spec["drill_id"])) < 4:
        errors.append("drill_id must be at least 4 characters")

    provider = str(spec["provider"])
    if provider not in ALLOWED_PROVIDERS:
        errors.append(f"unsupported provider: {provider}")

    env = str(spec["environment"])
    if env not in ALLOWED_ENVIRONMENTS:
        errors.append(f"unsupported environment: {env}")

    fault = str(spec["fault_type"])
    if fault not in ALLOWED_FAULT_TYPES:
        errors.append(f"unsupported fault_type: {fault}")

    cidr = str(spec["prefix_cidr"])
    if "/" not in cidr or len(cidr) < 7:
        errors.append("prefix_cidr must be a valid CIDR string")

    for asn_key in ("local_asn", "peer_asn"):
        asn = spec[asn_key]
        if type(asn) is not int or asn < 1 or asn > 4294967294:
            errors.append(f"{asn_key} must be an integer between 1 and 4294967294")

    for flag_key in ("failover_expected", "failover_succeeded", "blackhole_detected"):
        if type(spec[flag_key]) is not bool:
            errors.append(f"{flag_key} must be a boolean")

    for num_key, lo, hi in (
        ("max_convergence_ms", 1.0, 60000.0),
        ("simulated_convergence_ms", 0.0, 60000.0),
        ("max_loss_pct", 0.0, 100.0),
        ("simulated_loss_pct", 0.0, 100.0),
    ):
        val = spec[num_key]
        if type(val) not in (int, float) or float(val) < lo or float(val) > hi:
            errors.append(f"{num_key} must be a number between {lo} and {hi}")

    if len(str(spec["owner_team"])) < 2:
        errors.append("owner_team must be at least 2 characters")

    return (len(errors) == 0), errors


def load_drill_suites(root: Path) -> tuple[bool, list[dict[str, Any]], list[str]]:
    drill_dir = root / "drills"
    issues: list[str] = []
    if not drill_dir.exists():
        return False, [], ["drills/ directory missing"]

    files = sorted(drill_dir.glob("*.yaml"))
    if not files:
        return False, [], ["no YAML routing drill files found in drills/"]

    specs: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for path in files:
        data = parse_flat_yaml(path.read_text(encoding="utf-8"))
        ok, errs = validate_routing_drill(data)
        if not ok:
            issues.append(f"{path.stem}: {'; '.join(errs)}")
            continue
        did = str(data["drill_id"])
        if did in seen_ids:
            issues.append(f"duplicate drill_id: {did}")
            continue
        seen_ids.add(did)
        specs.append(data)

    return (len(issues) == 0), specs, issues


def compile_drill_artifacts(root: Path) -> dict[str, Any]:
    ok, specs, issues = load_drill_suites(root)
    if not ok:
        raise ValueError("; ".join(issues))

    results = evaluate_all_drills(specs)
    gen_dir = root / "generated"
    unified_dir = gen_dir / "unified-reports"
    unified_dir.mkdir(parents=True, exist_ok=True)

    ledger = DrillAuditLedger()
    passed_count = 0
    failed_count = 0
    written_files: list[str] = []
    junit_cases: list[str] = []
    summary_lines: list[str] = [
        "TRANSIT ROUTING FAILURE DRILLS — EXECUTION SUMMARY",
        "=" * 58,
    ]

    for res in results:
        if res.status == "PASS":
            passed_count += 1
        else:
            failed_count += 1

        prov_dir = gen_dir / res.provider
        prov_dir.mkdir(parents=True, exist_ok=True)
        out_path = prov_dir / f"{res.drill_id}.json"
        payload = res.to_dict()
        out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        written_files.append(str(out_path.relative_to(root)))
        ledger.append("evaluated_routing_drill", res.drill_id, payload)

        junit_cases.append(
            f'  <testcase classname="{res.provider}" name="{res.drill_id}" time="{res.simulated_convergence_ms / 1000.0:.4f}"/>'
        )
        summary_lines.append(
            f"[{res.status}] {res.drill_id} ({res.provider}/{res.fault_type}) "
            f"prefix={res.prefix_cidr} conv={res.simulated_convergence_ms}ms/{res.max_convergence_ms}ms"
        )

    csv_path = unified_dir / "transit-drills-matrix.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "drill_id",
            "provider",
            "environment",
            "fault_type",
            "prefix_cidr",
            "local_asn",
            "peer_asn",
            "failover_expected",
            "failover_succeeded",
            "simulated_convergence_ms",
            "max_convergence_ms",
            "simulated_loss_pct",
            "max_loss_pct",
            "blackhole_detected",
            "status",
            "owner_team",
            "drill_tags",
        ])
        for res in results:
            writer.writerow([
                res.drill_id,
                res.provider,
                res.environment,
                res.fault_type,
                res.prefix_cidr,
                res.local_asn,
                res.peer_asn,
                res.failover_expected,
                res.failover_succeeded,
                res.simulated_convergence_ms,
                res.max_convergence_ms,
                res.simulated_loss_pct,
                res.max_loss_pct,
                res.blackhole_detected,
                res.status,
                res.owner_team,
                "|".join(res.drill_tags),
            ])

    junit_path = unified_dir / "transit-drills-junit.xml"
    junit_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<testsuite name="transit-routing-failure-drills" tests="{len(results)}" failures="{failed_count}" errors="0">\n'
        + "\n".join(junit_cases)
        + "\n</testsuite>\n"
    )
    junit_path.write_text(junit_xml, encoding="utf-8")

    txt_path = unified_dir / "transit-drills-summary.txt"
    summary_lines.append("-" * 58)
    summary_lines.append(f"TOTAL={len(results)} PASS={passed_count} FAIL={failed_count}")
    txt_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    ledger_report = ledger.to_report()
    ledger_path = unified_dir / "transit-drills-audit-ledger.json"
    ledger_path.write_text(json.dumps(ledger_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return {
        "total_drills": len(results),
        "passed_count": passed_count,
        "failed_count": failed_count,
        "chain_valid": ledger_report["chain_valid"],
        "head_hash": ledger_report["head_hash"],
        "matrix_csv": str(csv_path.relative_to(root)),
        "junit_xml": str(junit_path.relative_to(root)),
        "summary_txt": str(txt_path.relative_to(root)),
        "ledger_json": str(ledger_path.relative_to(root)),
        "compiled_drill_files": written_files,
    }


def run_validate(root: Path) -> int:
    ok, specs, issues = load_drill_suites(root)
    if not ok:
        for err in issues:
            print(f"x {err}")
        return 1
    for s in specs:
        print(
            f"ok drill {s['drill_id']}: provider={s['provider']} fault={s['fault_type']} "
            f"prefix={s['prefix_cidr']} asn={s['local_asn']}->{s['peer_asn']} "
            f"max_conv={s['max_convergence_ms']}ms"
        )
    return 0


def run_run(root: Path) -> int:
    ok, specs, issues = load_drill_suites(root)
    if not ok:
        for err in issues:
            print(f"x {err}")
        return 1
    results = evaluate_all_drills(specs)
    print(json.dumps({"results": [r.to_dict() for r in results]}, indent=2))
    return 0 if all(r.status == "PASS" for r in results) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="drillctl")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("run")
    sub.add_parser("compile")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[2]
    if args.cmd == "validate":
        return run_validate(root)
    if args.cmd == "run":
        return run_run(root)
    if args.cmd == "compile":
        try:
            summary = compile_drill_artifacts(root)
        except ValueError as exc:
            print(f"x {exc}")
            return 1
        print(json.dumps(summary, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
