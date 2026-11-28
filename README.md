# Transit Routing Failure Drills

Declarative Transit Routing Failure Drills across BGP route withdrawal (`bgp-route-withdrawal`), Transit Gateway failover (`transit-gateway-failover`), asymmetric routing (`asymmetric-routing-drill`), and route flap dampening (`route-flap-dampening`), featuring strict schema and ASN/CIDR validation, failover and sinkhole assertions, convergence-time and packet-loss SLA gating, blackhole detection, JSON/CSV/JUnit XML/TXT reporting, SHA-256 audit ledger chaining, Terraform modules, OPA Rego guardrails, and implementations across 6 programming languages (Python, Go, Rust, TypeScript, PowerShell, and Bash).

Built and tested on Python 3.11+ (3.12 in container).

## 1. Executive summary

Manual network gamedays and ad-hoc route checks cannot reliably verify convergence speed, packet-loss budgets, or blackhole absence across BGP peerings, Transit Gateways, and hybrid WAN paths. This repository implements a deterministic routing failure drill engine (`drillctl`) where every drill scenario is declared as YAML under `drills/*.yaml`, validated against JSON Schema and ASN/CIDR/fault bounds, evaluated for failover success, blackhole absence, convergence SLA (`max_convergence_ms`), and packet-loss SLA (`max_loss_pct`), exported as provider JSONs, a unified CSV matrix, JUnit XML, and summary text, and chained into a tamper-evident SHA-256 ledger.

## 2. Business context

| Item | Statement |
| --- | --- |
| Problem | Unverified routing convergence times, hidden blackholes or packet loss during failovers, and non-repeatable WAN gamedays |
| Stakeholders | WAN & network engineers, cloud infrastructure/SRE teams, security/resilience engineers, CI/CD release owners |
| Drivers | Repeatable routing failure drills in Git, explicit convergence & packet-loss SLAs, blackhole detection, JUnit + SHA-256 auditability |
| Constraints | Full validation, evaluation, compilation, doctor checks, and unit/benchmark tests execute offline with zero cloud credentials |
| Validation scope | Schema & ASN/CIDR validation, failover & sinkhole checks, convergence & packet-loss SLA checks, JUnit/CSV/TXT/JSON compilation, ledger tamper detection, and unit tests |

## 3. Architecture at a glance

### 1. Transit Routing Drill Evaluation State Machine

```mermaid
stateDiagram-v2
    [*] --> DrillSpecs: Author 12 drills/*.yaml
    DrillSpecs --> SchemaGate: Validate ASN, CIDR, Fault & SLA
    SchemaGate --> DrillEvaluator: All 12 Drills Valid
    DrillEvaluator --> FailoverCheck: failover_expected=true
    DrillEvaluator --> SinkholeCheck: failover_expected=false
    FailoverCheck --> ReportCompiler: Emit JSON, CSV, JUnit, TXT & Ledger
    SinkholeCheck --> ReportCompiler: Emit JSON, CSV, JUnit, TXT & Ledger
    ReportCompiler --> [*]
```

### 2. Transit Routing Failure Drill Gameday Flow

```mermaid
journey
    title Transit Routing Failure Drill Gameday Flow
    section Fault Injection
      Withdraw BGP prefix or drop link: 5: NetOps
      Trigger TGW failover or flap storm: 5: NetOps
    section Convergence & Guardrails
      Measure RIB/FIB convergence ms: 5: DrillEngine
      Verify zero blackhole & loss SLA: 5: SRE
    section Audit & Evidence
      Write CSV, JUnit XML & summary TXT: 5: CI
      Chain SHA-256 ledger & archive run: 5: Auditor
```

### 3. Transit Routing Drills Capability Mindmap

```mermaid
mindmap
  root((Transit Routing Drills))
    Drill Providers
      BGP Route Withdrawal
      Transit Gateway Failover
      Asymmetric Routing Drill
      Route Flap Dampening
    Fault Types
      PRIMARY_LINK_DOWN
      BGP_WITHDRAWAL
      ROUTE_FLAP_STORM
      ASYMMETRIC_PATH_SHIFT
      BLACKHOLE_ROUTE_LEAK
    Outputs & Ledger
      Provider JSONs
      CSV Matrix & JUnit XML
      Summary TXT
      SHA-256 Audit Chain
```

### 4. Fault Injection to Ledger Pipeline

```mermaid
flowchart LR
    subgraph Faults["Injected Transit Faults"]
        W["BGP Withdrawal (ASN 65001)"]
        T["Link Down (ASN 65101)"]
        A["Asymmetry Shift (ASN 65201)"]
        F["Flap Storm (ASN 65301)"]
    end

    subgraph Gate["Convergence & Loss Gate"]
        E["drillctl Evaluator"]
        BH["Blackhole Flag Check"]
    end

    subgraph Out["Artifacts & Chain"]
        CSV["transit-drills-matrix.csv"]
        XML["transit-drills-junit.xml"]
        L["SHA-256 Drill Ledger"]
    end

    W & T & A & F --> E --> BH --> CSV & XML & L
```

### 5. Core Engine, Polyglot Tools & IaC Topology

```mermaid
flowchart TD
    subgraph Core["Python drillctl Engine"]
        CLI["cli.py (validate / run / compile)"]
        Eval["evaluator.py (SLA & Blackhole)"]
        Chain["ledger/drill_chain.py (SHA-256)"]
        CLI --> Eval --> Chain
    end

    subgraph Polyglot["Go, Rust & TypeScript Tools"]
        GoB["src/go_bgp_probe/bgp_probe.go"]
        RsT["src/rust_route_timer/route_timer.rs"]
        TsS["src/ts_convergence_sim/sim.ts"]
    end

    subgraph IaC["Terraform & Rego"]
        TF["infra/stacks/transit-routing-gameday-suite"]
        Rego["policies/transit_drill_guardrails.rego"]
    end

    CLI -.-> GoB & RsT & TsS
    CLI -.-> TF & Rego
```

All 45 unique Mermaid diagrams (5 core views above plus 40 specialized diagrams) are stored under `diagrams/` (`diagrams/bgp-convergence-and-failover/`, `diagrams/blackhole-and-asymmetric-paths/`, `diagrams/route-flap-and-dampening/`, `diagrams/telemetry-and-audit-ledger/`, and `diagrams/chaos-drill-orchestration/`).

## 4. Key design decisions

| Decision | Choice | Rejected alternative |
| --- | --- | --- |
| Declarative YAML drill specs | Store scenarios in `drills/*.yaml` with strict schema & ASN/CIDR checks | Unstructured runbooks or ad-hoc CLI commands without SLA bounds |
| Convergence & blackhole gates | Fail required failovers when convergence or loss exceeds SLA or blackholes occur | Treating slow convergence or packet loss as passing |
| Sinkhole & non-failover support | Support `failover_expected: false` assertions alongside `failover_expected: true` | Assuming every routing fault must trigger failover |
| Multi-format reporting + SHA-256 ledger | Export provider JSONs, CSV matrix, JUnit XML, summary TXT, and a chained SHA-256 ledger | Ephemeral terminal output without CI XML or audit chain |

## 5. Scope

- In scope: YAML routing drill parsing, schema and ASN (`1..4294967294`) / CIDR / fault-type validation, failover and sinkhole evaluation, convergence and packet-loss SLA checks, blackhole detection, provider JSON / CSV / JUnit XML / summary TXT compilation, SHA-256 ledger chaining and tamper verification, 5 Terraform modules + stack, OPA Rego guardrails, GitHub Actions CI workflow, 6 programming languages, 45 Mermaid diagram files under `diagrams/`, and 54 Markdown documents under `docs/`.
- Out of scope: live BGP session injection, Transit Gateway route-table mutations, or production WAN traffic disruption.

## 6. Technology stack (6 programming languages)

| Language / Component | Location | Responsibility |
| --- | --- | --- |
| Python 3.11+ | `src/drillctl/`, `ledger/`, `scripts/`, `tests/` | Core CLI (`validate`, `run`, `compile`), convergence/blackhole/loss evaluator, JUnit/CSV/TXT/JSON exporter, SHA-256 ledger, and unit/benchmark tests |
| Go | `src/go_bgp_probe/bgp_probe.go` | Prefix convergence budget evaluator |
| Rust | `src/rust_route_timer/route_timer.rs` | Convergence headroom calculator in milliseconds |
| TypeScript | `src/ts_convergence_sim/sim.ts` | Convergence SLA headroom and pass/fail simulator |
| PowerShell | `scripts/verify_drills_windows.ps1` | Automated Windows validation, run, compile, doctor, and unit test runner |
| Bash | `scripts/run_polyglot_drills.sh` | POSIX verification runner across Python and optional Go/Rust/Node toolchains |

## 7. Quick start (zero cloud accounts or live APIs needed)

```bash
git clone https://github.com/Adamson-lab/transit-routing-failure-drills && cd transit-routing-failure-drills
PYTHONPATH=src python3 -m drillctl.cli validate
PYTHONPATH=src python3 -m drillctl.cli run
PYTHONPATH=src python3 -m drillctl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## 8. Repository map

| Path | Content |
| --- | --- |
| `drills/` | 12 declarative YAML routing failure drill suites across BGP, TGW, asymmetry, and flap dampening |
| `src/drillctl/` | Python CLI (`cli.py`) and routing drill / SLA / blackhole evaluator (`evaluator.py`) |
| `src/go_bgp_probe/`, `src/rust_route_timer/`, `src/ts_convergence_sim/` | Go, Rust, and TypeScript convergence and headroom modules |
| `ledger/` | Tamper-evident SHA-256 hash chain (`DrillAuditLedger`) |
| `generated/` | Provider-grouped JSON drill results plus `unified-reports/` (`transit-drills-matrix.csv`, `transit-drills-junit.xml`, `transit-drills-summary.txt`, `transit-drills-audit-ledger.json`) |
| `infra/modules/`, `infra/stacks/` | 5 Terraform modules (`bgp-drill-injector`, `transit-failover-probe`, `route-table-snapshotter`, `convergence-telemetry-sink`, `drill-evidence-vault`) and gameday stack |
| `policies/`, `schema/`, `config/`, `templates/` | OPA Rego guardrails, JSON Schema, system defaults, and JUnit template |
| `scripts/`, `.github/workflows/` | Doctor preflight, evidence collector, Windows PowerShell & Bash runners, and GitHub Actions CI |
| `diagrams/`, `docs/` | 45 unique Mermaid `.mmd` diagrams across 5 subdirectories and 54 docs across 9 subdirectories |
| `tests/`, `benchmarks/` | Unit, SLA/blackhole failure, ledger tamper, and benchmark tests |

## 9. Validation status

| Check | Status | Notes |
| --- | --- | --- |
| Schema, ASN/CIDR/fault validation & drill suite checks | Tested | Verified via `PYTHONPATH=src python3 -m drillctl.cli validate` and `tests/test_drillctl.py` |
| Failover, convergence SLA, loss SLA & blackhole evaluation + JUnit/CSV/TXT/JSON export | Tested | Verified via `PYTHONPATH=src python3 -m drillctl.cli compile` |
| SHA-256 audit ledger tamper detection | Tested | Verified via `tests/test_drillctl.py` |
| Live `terraform validate` / `opa eval` | Not run here | Requires optional `terraform` and `opa` binaries |

## 10. License

MIT — see `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`. Contact: `favouradamson803@gmail.com`.
