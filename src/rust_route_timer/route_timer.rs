use std::env;

fn main() {
    let args: Vec<String> = env::args().collect();
    let prefix = args.get(1).map(|s| s.as_str()).unwrap_or("10.10.0.0/16");
    let budget_ms: f64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(1500.0);
    let observed_ms: f64 = args.get(3).and_then(|s| s.parse().ok()).unwrap_or(420.0);
    let headroom_ms = budget_ms - observed_ms;
    println!(
        "rust_route_timer prefix={} observed_ms={:.2} budget_ms={:.2} headroom_ms={:.2} passed={}",
        prefix,
        observed_ms,
        budget_ms,
        headroom_ms,
        headroom_ms >= 0.0
    );
}
