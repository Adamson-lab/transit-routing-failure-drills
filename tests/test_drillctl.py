from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from drillctl.cli import (
    compile_drill_artifacts,
    parse_flat_yaml,
    run_validate,
    validate_routing_drill,
)
from drillctl.evaluator import evaluate_all_drills, evaluate_routing_drill
from ledger.drill_chain import DrillAuditLedger
from scripts.doctor import run_doctor


class TestTransitRoutingFailureDrills(unittest.TestCase):
    def test_validation_positive_and_negative_cases(self) -> None:
        valid = {
            "drill_id": "drill-test-001",
            "provider": "bgp-route-withdrawal",
            "environment": "prod",
            "fault_type": "BGP_WITHDRAWAL",
            "prefix_cidr": "10.10.0.0/16",
            "local_asn": 64512,
            "peer_asn": 65001,
            "failover_expected": True,
            "max_convergence_ms": 1500.0,
            "simulated_convergence_ms": 420.0,
            "max_loss_pct": 0.5,
            "simulated_loss_pct": 0.1,
            "failover_succeeded": True,
            "blackhole_detected": False,
            "owner_team": "core-wan",
        }
        ok, errs = validate_routing_drill(valid)
        self.assertTrue(ok, errs)

        invalid = {
            "drill_id": "x",
            "provider": "invalid-provider",
            "environment": "lab",
            "fault_type": "UNKNOWN_FAULT",
            "prefix_cidr": "invalid",
            "local_asn": 0,
            "peer_asn": 5000000000,
            "failover_expected": "yes",
            "max_convergence_ms": -10,
            "simulated_convergence_ms": -1,
            "max_loss_pct": 120,
            "simulated_loss_pct": -2,
            "failover_succeeded": 1,
            "blackhole_detected": "no",
            "owner_team": "a",
        }
        bad_ok, bad_errs = validate_routing_drill(invalid)
        self.assertFalse(bad_ok)
        self.assertGreaterEqual(len(bad_errs), 10)

    def test_failover_sinkhole_sla_and_blackhole_evaluation(self) -> None:
        sinkhole_spec = {
            "drill_id": "drill-sink-001",
            "provider": "asymmetric-routing-drill",
            "environment": "dev",
            "fault_type": "BLACKHOLE_ROUTE_LEAK",
            "prefix_cidr": "10.99.0.0/16",
            "local_asn": 64530,
            "peer_asn": 65203,
            "failover_expected": False,
            "max_convergence_ms": 2000.0,
            "simulated_convergence_ms": 120.0,
            "max_loss_pct": 100.0,
            "simulated_loss_pct": 100.0,
            "failover_succeeded": False,
            "blackhole_detected": True,
            "owner_team": "net-sec",
        }
        res_sink = evaluate_routing_drill(sinkhole_spec)
        self.assertEqual(res_sink.status, "PASS")

        slow_blackhole_spec = {
            "drill_id": "drill-bad-001",
            "provider": "bgp-route-withdrawal",
            "environment": "prod",
            "fault_type": "BGP_WITHDRAWAL",
            "prefix_cidr": "10.10.0.0/16",
            "local_asn": 64512,
            "peer_asn": 65001,
            "failover_expected": True,
            "max_convergence_ms": 1000.0,
            "simulated_convergence_ms": 2400.0,
            "max_loss_pct": 0.5,
            "simulated_loss_pct": 0.1,
            "failover_succeeded": True,
            "blackhole_detected": True,
            "owner_team": "core-wan",
        }
        res_bad = evaluate_routing_drill(slow_blackhole_spec)
        self.assertEqual(res_bad.status, "FAIL")
        self.assertFalse(res_bad.convergence_within_sla)
        self.assertTrue(res_bad.blackhole_detected)

    def test_compile_and_ledger_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "drills").mkdir()
            (root / "drills" / "d1.yaml").write_text(
                "drill_id: drill-tmp-001\n"
                "provider: transit-gateway-failover\n"
                "environment: prod\n"
                "fault_type: PRIMARY_LINK_DOWN\n"
                "prefix_cidr: 10.20.0.0/16\n"
                "local_asn: 64520\n"
                "peer_asn: 65101\n"
                "failover_expected: true\n"
                "max_convergence_ms: 1800.0\n"
                "simulated_convergence_ms: 510.0\n"
                "max_loss_pct: 0.25\n"
                "simulated_loss_pct: 0.08\n"
                "failover_succeeded: true\n"
                "blackhole_detected: false\n"
                "owner_team: cloud-transit\n",
                encoding="utf-8",
            )
            summary = compile_drill_artifacts(root)
            self.assertEqual(summary["total_drills"], 1)
            self.assertEqual(summary["passed_count"], 1)
            self.assertTrue(summary["chain_valid"])
            self.assertTrue((root / summary["matrix_csv"]).exists())
            self.assertTrue((root / summary["junit_xml"]).exists())
            self.assertTrue((root / summary["summary_txt"]).exists())
            junit_text = (root / summary["junit_xml"]).read_text(encoding="utf-8")
            self.assertIn('tests="1" failures="0"', junit_text)

        ledger = DrillAuditLedger()
        ledger.append("evaluated_routing_drill", "drill-tmp-001", {"status": "PASS"})
        self.assertTrue(ledger.verify()[0])

        ledger._entries[0] = ledger._entries[0].__class__(
            seq=1,
            prev_hash="0" * 64,
            operation="evaluated_routing_drill",
            drill_id="drill-tmp-001",
            payload_json='{"status":"FAIL"}',
            entry_hash=ledger._entries[0].entry_hash,
        )
        ok, _ = ledger.verify()
        self.assertFalse(ok)

    def test_doctor_validate_and_bench(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(run_doctor(root), 0)
        self.assertEqual(run_validate(root), 0)
        parsed = parse_flat_yaml("failover_expected: true\nlocal_asn: 64512\nmax_loss_pct: 0.5\n")
        self.assertEqual(parsed, {"failover_expected": True, "local_asn": 64512, "max_loss_pct": 0.5})

        sample = {
            "drill_id": "drill-bench-001",
            "provider": "bgp-route-withdrawal",
            "environment": "prod",
            "fault_type": "BGP_WITHDRAWAL",
            "prefix_cidr": "10.10.0.0/16",
            "local_asn": 64512,
            "peer_asn": 65001,
            "failover_expected": True,
            "max_convergence_ms": 1500.0,
            "simulated_convergence_ms": 420.0,
            "max_loss_pct": 0.5,
            "simulated_loss_pct": 0.1,
            "failover_succeeded": True,
            "blackhole_detected": False,
            "owner_team": "core-wan",
        }
        iters = 1000
        t0 = time.perf_counter()
        for _ in range(iters):
            out = evaluate_all_drills([sample])
            self.assertEqual(out[0].status, "PASS")
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        print(f"BENCH evaluate_all_drills ({iters} ops): {elapsed_ms:.2f} ms ({(elapsed_ms / iters) * 1000:.2f} us/op)")


if __name__ == "__main__":
    unittest.main()
