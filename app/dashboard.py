from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean

LOG_PATH = Path(__file__).resolve().parents[1] / "data" / "logs.jsonl"


def _percentile(values: list[float], percentile: float) -> float:
    if not values:
        return 0.0
    values = sorted(values)
    index = (len(values) - 1) * percentile / 100
    lower, upper = int(index), min(int(index) + 1, len(values) - 1)
    return values[lower] + (values[upper] - values[lower]) * (index - lower)


def _timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def dashboard_data(log_path: Path = LOG_PATH) -> dict:
    rows = []
    for line in log_path.read_text(encoding="utf-8").splitlines() if log_path.exists() else ():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    cutoff = datetime.now(timezone.utc) - timedelta(minutes=60)
    rows = [row for row in rows if _timestamp(row.get("ts", "1970-01-01T00:00:00Z")) >= cutoff]
    received = [row for row in rows if row.get("event") == "request_received"]
    failed = [row for row in rows if row.get("event") == "request_failed"]
    responses = [row for row in rows if row.get("event") == "response_sent"]
    latencies = [float(row.get("latency_ms", 0)) for row in responses]
    costs = [float(row.get("cost_usd", 0)) for row in responses]
    tokens_in = sum(int(row.get("tokens_in", 0)) for row in responses)
    tokens_out = sum(int(row.get("tokens_out", 0)) for row in responses)
    errors = {}
    for row in failed:
        name = row.get("error_type", "unknown")
        errors[name] = errors.get(name, 0) + 1

    return {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "latency": {f"p{p}": round(_percentile(latencies, p), 1) for p in (50, 95, 99)},
        "traffic": {"count": len(received), "per_minute": round(len(received) / 60, 2)},
        "errors": {
            "rate_pct": round(len(failed) / len(received) * 100, 2) if received else 0,
            "breakdown": errors,
        },
        "cost": {"total": round(sum(costs), 4)},
        "tokens": {"input": tokens_in, "output": tokens_out, "total": tokens_in + tokens_out},
        "quality": {"mean": round(mean(float(row.get("quality_score", 0)) for row in responses), 2) if responses else 0},
    }


def dashboard_html() -> str:
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Day 13 AI Observability</title><style>
:root{color-scheme:dark;--bg:#0b1020;--card:#151d33;--muted:#91a0bd;--accent:#67e8f9;--line:#293552}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#f4f7ff;font:15px system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:32px 20px}
header{display:flex;justify-content:space-between;align-items:end;margin-bottom:24px}h1{font-size:28px;margin:0 0 5px}p{color:var(--muted);margin:0}.updated{font-size:12px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;min-height:180px}.card h2{font-size:15px;margin:0 0 18px}.value{font-size:32px;font-weight:700;color:var(--accent)}.unit{color:var(--muted);font-size:12px}.sub{display:flex;gap:18px;margin-top:18px;color:var(--muted)}.sub b{display:block;color:#fff;font-size:17px}.bar{height:7px;background:#27314d;border-radius:8px;margin:14px 0 7px;overflow:hidden}.bar i{display:block;height:100%;background:var(--accent);border-radius:8px}.ok{color:#86efac}.bad{color:#fda4af}.breakdown{margin-top:16px;color:var(--muted);font-size:13px}.breakdown span{display:inline-block;margin:3px 10px 0 0;color:#fff}@media(max-width:800px){.grid{grid-template-columns:1fr 1fr}}@media(max-width:540px){header{display:block}.updated{margin-top:10px}.grid{grid-template-columns:1fr}}
</style></head><body><main><header><div><h1>Day 13 AI Observability</h1><p>Live view of the last 60 minutes</p></div><p class="updated">Updated <span id="updated">—</span> · refresh 30s</p></header><section class="grid">
<article class="card"><h2>Latency percentiles</h2><div class="sub"><div><b id="p50">—</b>P50 ms</div><div><b id="p95">—</b>P95 ms</div><div><b id="p99">—</b>P99 ms</div></div><div class="bar"><i id="latency-bar"></i></div><p>P95 SLO ≤ 3000 ms</p></article>
<article class="card"><h2>Request traffic</h2><div class="value" id="traffic">—</div><div class="unit">requests / minute</div><p class="sub"><span><b id="request-count">—</b>requests</span><span class="ok">SLO ≥ 1 / min</span></p></article>
<article class="card"><h2>Error rate and breakdown</h2><div class="value" id="error-rate">—</div><div class="unit">error rate</div><div class="breakdown" id="errors">No errors</div><p>SLO ≤ 2%</p></article>
<article class="card"><h2>Cost over time</h2><div class="value">$<span id="cost">—</span></div><div class="unit">total USD</div><div class="bar"><i id="cost-bar"></i></div><p>SLO ≤ $2.50</p></article>
<article class="card"><h2>Input and output tokens</h2><div class="value" id="tokens">—</div><div class="unit">total tokens</div><p class="sub"><span><b id="tokens-in">—</b>input</span><span><b id="tokens-out">—</b>output</span></p></article>
<article class="card"><h2>Quality proxy</h2><div class="value" id="quality">—</div><div class="unit">mean score / 1.0</div><div class="bar"><i id="quality-bar"></i></div><p>SLO ≥ 0.75</p></article>
</section></main><script>
const $=id=>document.getElementById(id); const fmt=n=>Number(n).toLocaleString();
async function refresh(){const d=await fetch('/dashboard/data').then(r=>r.json());$('updated').textContent=new Date(d.updated_at).toLocaleTimeString();
['p50','p95','p99'].forEach(k=>$(k).textContent=fmt(d.latency[k]));$('latency-bar').style.width=Math.min(d.latency.p95/30,100)+'%';
$('traffic').textContent=d.traffic.per_minute;$('request-count').textContent=fmt(d.traffic.count);$('error-rate').textContent=d.errors.rate_pct+'%';
$('errors').innerHTML=Object.entries(d.errors.breakdown).map(([k,v])=>`<span>${k}: ${v}</span>`).join('')||'No errors';$('cost').textContent=d.cost.total.toFixed(4);$('cost-bar').style.width=Math.min(d.cost.total/2.5*100,100)+'%';
$('tokens').textContent=fmt(d.tokens.total);$('tokens-in').textContent=fmt(d.tokens.input);$('tokens-out').textContent=fmt(d.tokens.output);$('quality').textContent=d.quality.mean.toFixed(2);$('quality-bar').style.width=d.quality.mean*100+'%'}
refresh().catch(()=>{});setInterval(()=>refresh().catch(()=>{}),30000);
</script></body></html>"""
