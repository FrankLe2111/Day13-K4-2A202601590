from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import streamlit as st


LOG_PATH = Path(__file__).resolve().parents[1] / "data" / "logs.jsonl"


@st.cache_data(ttl=30)
def load_logs() -> pd.DataFrame:
    records: list[dict] = []
    if LOG_PATH.exists():
        for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    frame = pd.DataFrame(records)
    if frame.empty or "ts" not in frame:
        return pd.DataFrame()

    frame["ts"] = pd.to_datetime(frame["ts"], utc=True, errors="coerce")
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=60)
    return frame[frame["ts"] >= cutoff].copy()


def numeric(frame: pd.DataFrame, column: str) -> pd.Series:
    if column not in frame:
        return pd.Series(dtype="float64")
    return pd.to_numeric(frame[column], errors="coerce").dropna()


st.set_page_config(page_title="AI Observability Dashboard", layout="wide")
st.title("Day 13 — AI Observability Dashboard")
st.caption("Source: data/logs.jsonl · Time range: last 60 minutes · Refresh/cache: 30 seconds")

logs = load_logs()
if logs.empty:
    st.warning("Không có log trong 60 phút gần nhất. Hãy chạy API và scripts/load_test.py.")
    st.stop()

responses = logs[logs.get("event", pd.Series(index=logs.index, dtype=str)) == "response_sent"]
received = logs[logs.get("event", pd.Series(index=logs.index, dtype=str)) == "request_received"]
failed = logs[logs.get("event", pd.Series(index=logs.index, dtype=str)) == "request_failed"]

latencies = numeric(responses, "latency_ms")
p50 = latencies.quantile(0.50) if not latencies.empty else 0
p95 = latencies.quantile(0.95) if not latencies.empty else 0
p99 = latencies.quantile(0.99) if not latencies.empty else 0
error_rate = len(failed) / len(received) * 100 if len(received) else 0
cost = numeric(responses, "cost_usd").sum()
tokens_in = numeric(responses, "tokens_in").sum()
tokens_out = numeric(responses, "tokens_out").sum()
quality = numeric(responses, "quality_score").mean()
quality = 0 if pd.isna(quality) else quality

left, middle, right = st.columns(3)
with left:
    st.subheader("1. Latency percentiles")
    a, b, c = st.columns(3)
    a.metric("P50", f"{p50:.0f} ms")
    b.metric("P95", f"{p95:.0f} ms", delta=f"{p95 - 3000:.0f} vs SLO", delta_color="inverse")
    c.metric("P99", f"{p99:.0f} ms")
    st.caption("Threshold: P95 ≤ 3000 ms")

with middle:
    st.subheader("2. Request traffic")
    st.metric("Traffic", f"{len(received) / 60:.2f} req/min")
    st.caption(f"{len(received)} requests in the current 60-minute window")

with right:
    st.subheader("3. Error rate and breakdown")
    st.metric("Error rate", f"{error_rate:.2f}%", delta=f"{error_rate - 2:.2f} vs SLO", delta_color="inverse")
    if "error_type" in failed and not failed.empty:
        st.dataframe(failed["error_type"].fillna("unknown").value_counts(), use_container_width=True)
    else:
        st.caption("No request errors · Threshold: ≤ 2%")

left, middle, right = st.columns(3)
with left:
    st.subheader("4. Cost")
    st.metric("Total cost", f"${cost:.4f} USD")
    st.caption("Daily budget threshold: ≤ $2.50")

with middle:
    st.subheader("5. Input and output tokens")
    a, b = st.columns(2)
    a.metric("Input", f"{tokens_in:,.0f}")
    b.metric("Output", f"{tokens_out:,.0f}")
    st.caption(f"Total: {tokens_in + tokens_out:,.0f} tokens")

with right:
    st.subheader("6. Quality proxy")
    st.metric("Mean quality", f"{quality:.2f}", delta=f"{quality - 0.75:.2f} vs SLO")
    st.caption("Threshold: mean ≥ 0.75")

st.divider()
st.caption(f"Loaded {len(logs)} records from {LOG_PATH}")
