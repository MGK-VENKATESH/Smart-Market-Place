"""Module 3 · compact probabilistic data structures (Sessions 13–18)."""
import json
from pathlib import Path
import streamlit as st
from marketplace.module03 import ROOT, run_all

RESULTS=ROOT/"results"
st.title("Module 3 · Probabilistic Data Structures")
st.caption("Sessions 13–18 · compact membership, cardinality, frequency, latency, duplicate and heavy-hitter summaries")
st.markdown("Bloom filters and sketches are approximate: they save memory at the cost of explicitly measured error. Exact catalogue lookups remain authoritative; no user data or network service is required.")
if st.button("Run Module 3 experiments", type="primary"):
    with st.spinner("Running seeded experiments and writing reproducible artifacts…"):
        try:
            data=run_all(RESULTS)
            st.success("Sessions 13–18 completed. Results and expected/observed artifacts are saved locally.")
        except Exception as exc:
            st.error(f"Experiment failed: {type(exc).__name__}: {exc}")
            data=None
else:
    p=RESULTS/"module03.json"
    data=json.loads(p.read_text()) if p.exists() else None
if data:
    checks=data.get("checks",{})
    cols=st.columns(4)
    cols[0].metric("Bloom false-positive rate",f"{data['session13']['observed_fpr']:.2%}")
    cols[1].metric("HLL unique estimate",f"{data['session14']['hll_estimate']:,}",f"exact {data['session14']['exact_unique']:,}")
    cols[2].metric("CMS dimensions",f"{data['session15']['width']} × {data['session15']['depth']}")
    cols[3].metric("Latency p99",f"{data['session16']['quantiles']['0.99']['estimate']:.1f}")
    st.subheader("Session evidence")
    labels={13:"Bloom filter membership",14:"HyperLogLog unique visitors",15:"Count-Min query frequency",16:"t-digest latency quantiles",17:"Near-duplicate candidates",18:"Misra–Gries heavy hitters"}
    for n,label in labels.items():
        item=data[f"session{n}"]
        with st.expander(f"Session {n} · {label}",expanded=n==13):
            st.json(item)
    st.subheader("Correctness checks")
    for name,ok in checks.items(): st.write(("✅ " if ok else "❌ ")+name.replace("_"," "))
    st.info("Interpretation: Bloom filters may return false positives but standard insertion has no false negatives. Count-Min estimates are one-sided for nonnegative updates. HLL/t-digest errors are empirical. Session 17 uses exact Jaccard over shingle sets; SimHash Hamming is a separate signal. Misra–Gries returns candidates, whose displayed ranking is checked against exact fixture counts.")
else:
    st.info("No Module 3 result yet. Choose Run Module 3 experiments to produce Sessions 13–18 artifacts.")
