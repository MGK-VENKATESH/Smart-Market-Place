"""Automatic, presentation-ready results dashboard for AEDS Sessions 1-18."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from marketplace.module01 import run_all as run_module1
from marketplace.module02 import run_all as run_module2
from marketplace.module03 import run_all as run_module3, TITLES as M3_TITLES

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

SESSIONS = [
    (1, "Computational models & baseline", "RAM, external-memory, cache-oblivious and PRAM/work-span models; exact linear-search baseline."),
    (2, "Hardware performance bottlenecks", "Cache locality, branch prediction, SIMD, NUMA and GPU-memory hierarchy traces."),
    (3, "Amortised analysis", "Dynamic event storage, doubling arrays, accounting method and potential method."),
    (4, "Expected complexity & fingerprints", "Expected hash lookup, fingerprint collisions and exact duplicate verification."),
    (5, "Profiling-driven optimisation", "Profile a workload, locate its bottleneck and compare before/after performance."),
    (6, "Choosing the right computational model", "Compare scan, batch and category-index alternatives using measured workload costs."),
    (7, "Fenwick & lazy segment trees", "Point updates, prefix/range sums, lazy range-add and range-sum queries."),
    (8, "Persistent catalogue snapshots", "Path-copying persistent segment tree; preserve and query historical versions."),
    (9, "Suffix arrays & LCP", "Suffix-array ordering, longest common prefixes and substring lookup."),
    (10, "Suffix automaton", "Represent substrings using states, transitions, suffix links and clone states."),
    (11, "Heavy-Light Decomposition", "Tree path queries and point updates; link-cut-tree operations are a guided trace."),
    (12, "Mo's algorithm & sqrt decomposition", "Offline distinct-range queries and square-root range-sum queries."),
] + [(n, title, "Probabilistic data structures · exact-reference evaluation") for n,title in M3_TITLES.items()]


def read_result(number: int) -> dict | None:
    path = RESULTS / f"session{number:02d}" / "results.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def execute_all_sessions() -> None:
    """Run every experiment once and persist the results under results/sessionXX."""
    progress = st.progress(0, text="Preparing all 18 experiments…")
    status = st.status("Running Sessions 1–18", expanded=True)

    def update(number: int, title: str) -> None:
        progress.progress(number / 18, text=f"Completed Session {number:02d} of 18 · {title}")
        status.write(f"Session {number:02d}: {title} — completed")

    try:
        run_module1(RESULTS, progress=update)
        run_module2(RESULTS, progress=update)
        run_module3(RESULTS, progress=update)
        progress.progress(1.0, text="All 18 sessions completed")
        status.update(label="All 18 experiments completed", state="complete", expanded=False)
        st.session_state["aeds_sessions_last_run_ok"] = True
    except Exception as exc:  # show the actual failure instead of silently claiming PASS
        status.update(label="Some experiments could not complete", state="error", expanded=True)
        st.error(f"Experiment execution stopped: {type(exc).__name__}: {exc}")
        st.session_state["aeds_sessions_last_run_ok"] = False
    finally:
        st.session_state["aeds_sessions_auto_run_done"] = True


def metric_row(items: list[tuple[str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)


def render_output(number: int, data: dict) -> None:
    """Render concise, useful results directly; no collapsed JSON/expanders."""
    if number == 1:
        rows = []
        for case in data.get("cases", []):
            rows.append({
                "Records": case.get("size"), "Matches": case.get("matches"),
                "Predicate comparisons": case.get("counts", {}).get("predicate_comparisons"),
                "Counted operations": case.get("counts", {}).get("counted_operations"),
                "Median (µs)": round(case.get("timing", {}).get("median_us", 0), 3),
                "Correct": "PASS" if case.get("correct") else "FAIL",
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption("Baseline query: laptop category, positive stock and price below ₹60,000. Timings are local measurements.")

    elif number == 2:
        rows = []
        for case in data.get("cases", []):
            timing = case.get("timing", {})
            rows.append({
                "Records": case.get("size"),
                "Contiguous (µs)": round(timing.get("contiguous", {}).get("median_us", 0), 3),
                "Scattered (µs)": round(timing.get("scattered", {}).get("median_us", 0), 3),
                "NumPy (µs)": round(timing.get("numpy_vectorized", {}).get("median_us", 0), 3),
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        branch = data.get("branch_trace", {})
        grouped = branch.get("grouped", {})
        alternating = branch.get("alternating", {})
        metric_row([
            ("Grouped branch misses", str(grouped.get("mispredictions", "—"))),
            ("Alternating branch misses", str(alternating.get("mispredictions", "—"))),
        ])
        st.caption("Cache, branch, NUMA and GPU figures include simulations or guided assumptions; they are not hardware-counter measurements.")

    elif number == 3:
        rows = [{"Events": x.get("size"), "Capacity": x.get("capacity"), "Copies": x.get("observed_copies"),
                 "Total cost": x.get("total_cost"), "Amortised sum": x.get("amortized_sum"),
                 "Correct": "PASS" if x.get("correct") else "FAIL"} for x in data.get("cases", [])]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.info("The occasional resize is expensive, but the total copying over a sequence is linear; append has amortised O(1) cost.")

    elif number == 4:
        rows = []
        for case in data.get("cases", []):
            for width in case.get("widths", []):
                rows.append({"Records": case.get("size"), "Fingerprint bits": width.get("bits"),
                             "Comparisons": width.get("comparisons"), "Collision checks": width.get("collision_checks"),
                             "Correct": "PASS" if width.get("correct") else "FAIL"})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        collision = data.get("collision_demo", {})
        observed = collision.get("observed", {})
        metric_row([("Forced collision width", f"{observed.get('bits', '—')} bits"),
                    ("Exact collision checks", str(observed.get("collision_checks", "—")))])
        st.caption("Fingerprints narrow candidates; exact text comparison protects correctness when collisions occur.")

    elif number == 5:
        timing = data.get("timing", {})
        before = timing.get("before", {}).get("median_us", 0)
        after = timing.get("after", {}).get("median_us", 0)
        metric_row([("Before optimisation", f"{before:,.2f} µs"),
                    ("After optimisation", f"{after:,.2f} µs"),
                    ("Measured speedup", f"{data.get('speedup', 0):.2f}×")])
        correctness = data.get("correctness", {})
        st.success("Full pipeline output matches before and after optimisation." if correctness.get("full_pipeline_equal") else "Correctness comparison failed.")
        st.write(f"**Profiled bottleneck:** {data.get('measured_bottleneck', 'Not recorded')}")
        st.caption("Measured speedup is specific to this fixed workload and machine; the optimisation also uses additional memory.")

    elif number == 6:
        rows = []
        for case in data.get("cases", []):
            timing = case.get("timing", {})
            rows.append({"Records": case.get("size"),
                         "Repeated scan (µs)": round(timing.get("repeated_scan", {}).get("median_us", 0), 3),
                         "One-pass batch (µs)": round(timing.get("one_pass_batch", {}).get("median_us", 0), 3),
                         "Category index (µs)": round(timing.get("category_index", {}).get("median_us", 0), 3),
                         "Index build (µs)": round(timing.get("index_build", {}).get("median_us", 0), 3),
                         "Choice": case.get("one_batch_choice", "—")})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.info(data.get("baseline_choice", "Model selection summary unavailable."))

    elif number == 7:
        rows = [{"Range [start, end)": f"[{x['range'][0]}, {x['range'][1]})", "Expected": x.get("expected"),
                 "Fenwick": x.get("fenwick"), "Segment tree": x.get("segment"),
                 "Match": x.get("expected") == x.get("fenwick") == x.get("segment")}
                for x in data.get("range_checks", [])]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        update = data.get("update_check", {})
        metric_row([("Expected total after update", str(update.get("expected_total", "—"))),
                    ("Fenwick total", str(update.get("fenwick_total", "—"))),
                    ("Segment tree total", str(update.get("segment_total", "—")))])
        st.caption("Fenwick point update/range sum: O(log n). Lazy segment-tree range add/range sum: O(log n).")

    elif number == 8:
        rows = [{"Version": f"V{x.get('version')}", "Total stock": x.get("total_stock"),
                 "First four products": x.get("first_four")} for x in data.get("versions", [])]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.success("Previous versions remain unchanged." if data.get("correctness", {}).get("old_version_unchanged") else "Historical version check failed.")
        st.caption("Path copying creates O(log n) new nodes for a point update while sharing unchanged subtrees.")

    elif number == 9:
        rows = [{"Pattern": key, "Found": "YES" if value else "NO"}
                for key, value in data.get("substring_queries", {}).items()]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.write("**Suffix array positions:**", data.get("suffix_array_positions", []))
        st.write("**Adjacent LCP values:**", data.get("lcp_adjacent", []))
        st.caption(data.get("construction_note", ""))

    elif number == 10:
        rows = [{"Pattern": key if key else "(empty string)", "Found": "YES" if value else "NO"}
                for key, value in data.get("substring_queries", {}).items()]
        metric_row([("Automaton states", str(data.get("state_count", "—"))),
                    ("Transitions", str(data.get("transition_count", "—")))])
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption("Construction is O(n) under the stated alphabet/map assumptions; membership is O(m) expected.")

    elif number == 11:
        rows = [{"Path": f"{x.get('u')} → {x.get('v')}", "Expected sum": x.get("expected"),
                 "HLD sum": x.get("sum"), "Match": x.get("sum") == x.get("expected")}
                for x in data.get("path_queries", [])]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        update = data.get("point_update", {})
        metric_row([("Updated node", str(update.get("node", "—"))),
                    ("New node value", str(update.get("new_value", "—"))),
                    ("Updated path sum", str(update.get("path_5_to_4_after_update", "—")))])
        st.caption("HLD path query: O(log² n) with a logarithmic range structure. Link-cut tree is a guided trace, not a complete implementation.")

    elif number == 12:
        rows = [{"Range [start, end)": f"[{x['range'][0]}, {x['range'][1]})", "Expected distinct": x.get("expected"),
                 "Mo answer": x.get("mo_answer"), "Match": x.get("expected") == x.get("mo_answer")}
                for x in data.get("distinct_queries", [])]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        metric_row([("Mo pointer movements", str(data.get("mo_pointer_movement", "—"))),
                    ("Naive scanned elements", str(data.get("naive_scan_elements", "—")))])
        sqrt_rows = [{"Range": f"[{x['range'][0]}, {x['range'][1]})", "Expected sum": x.get("expected"),
                      "Sqrt sum": x.get("sqrt_sum"), "Match": x.get("expected") == x.get("sqrt_sum")}
                     for x in data.get("sqrt_decomposition_sum_checks", [])]
        st.markdown("**Square-root decomposition checks**")
        st.dataframe(pd.DataFrame(sqrt_rows), hide_index=True, use_container_width=True)

    elif number >= 13:
        st.dataframe(pd.DataFrame(data.get("rows", [])), hide_index=True, use_container_width=True)
        st.caption(data.get("explanation", ""))
        for trace in data.get("guided_traces", []): st.write(trace)
        if data.get("review_pairs"): st.dataframe(pd.DataFrame(data["review_pairs"]), hide_index=True)
        if data.get("exact_top10"): st.write("Exact top 10", data["exact_top10"])
        if data.get("guarantees"): st.write(data["guarantees"])

def render_session(number: int, title: str, description: str) -> None:
    data = read_result(number)
    with st.container(border=True):
        left, right = st.columns([0.78, 0.22])
        with left:
            st.markdown(f"#### Session {number:02d} · {title}")
            st.caption(description)
        with right:
            if data and data.get("status", "passed") == "passed":
                st.success("PASS", icon="✅")
            elif data:
                st.warning("CHECK", icon="⚠️")
            else:
                st.error("NO RESULT", icon="❌")
        if data:
            st.caption(f"Artifact: `{data.get('artifact', '—')}` · Last run: {data.get('run_utc', '—')[:19].replace('T', ' ')} UTC")
            render_output(number, data)
        else:
            st.warning("No result file found. Use the Run all sessions button above to execute this experiment.")


# ---------- Page layout ----------
st.markdown("<div class='sessions-hero'><div class='sessions-eyebrow'>ALGORITHM ENGINEERING FOR DATA SYSTEMS · M.TECH SEMESTER 2</div><h1>Project Lab · Sessions 01–18</h1><p>All experiments run automatically and their measured outputs appear below. No terminal commands or collapsed result panels are required.</p></div>", unsafe_allow_html=True)

run_clicked = st.button("↻  Run all 18 sessions again", type="primary", use_container_width=False)
if run_clicked or not st.session_state.get("aeds_sessions_auto_run_done", False):
    execute_all_sessions()

all_results = [read_result(i) for i in range(1, 19)]
passed = sum(1 for item in all_results if item and item.get("status", "passed") == "passed")
failed = sum(1 for item in all_results if item and item.get("status") not in (None, "passed"))
not_run = 18 - passed - failed

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Sessions completed", f"{passed}/18")
m2.metric("Module 1 · Sessions 1–6", f"{sum(bool(x) for x in all_results[:6])}/6")
m3.metric("Module 2 · Sessions 7–12", f"{sum(bool(x) for x in all_results[6:12])}/6")
m5.metric("Module 3 · Sessions 13–18", f"{sum(bool(x) for x in all_results[12:])}/6")
m4.metric("Needs attention", str(failed + not_run))

if passed == 18 and failed == 0:
    st.success("All 18 session experiments have result files and passed their built-in checks.")
else:
    st.info(f"Current result status: {passed} passed · {failed} failed · {not_run} not run.")

st.markdown("### Module 1 · Algorithm Engineering & Hardware-Aware Analysis")
st.caption("Sessions 01–06 · Computational models, hardware effects, amortised and expected analysis, profiling and model selection")
for start in (0, 2, 4):
    cols = st.columns(2, gap="large")
    for col, session in zip(cols, SESSIONS[start:start + 2]):
        with col:
            render_session(*session)

st.markdown("### Module 2 · Advanced Data Structures")
st.caption("Sessions 07–12 · Range-query structures, persistence, text indexes, tree decomposition and offline queries")
for start in (6, 8, 10):
    cols = st.columns(2, gap="large")
    for col, session in zip(cols, SESSIONS[start:start + 2]):
        with col:
            render_session(*session)

st.markdown("### Module 3 · Probabilistic Data Structures")
for start in (12, 14, 16):
    for col, session in zip(st.columns(2, gap="large"), SESSIONS[start:start+2]):
        with col: render_session(*session)

st.markdown("### Academic implementation notes")
st.info("Session 09 uses an executable suffix-array reference implementation; DC3 is shown as a guided construction trace. Session 11 implements Heavy-Light Decomposition; link-cut-tree operations are a guided trace, not a complete production implementation. Hardware cache/NUMA/GPU examples in Session 02 include simulations and stated assumptions rather than measured hardware counters.")
st.caption("Raw experiment files are saved in results/session01 through results/session18. Re-run all experiments at any time with the button at the top of this page.")
