"""Generate data tables for the reports from evidence/ (reports/generated/*.md) and the Pareto data for the web lab.

    python -m ascent.report

Narrative reports in reports/*.md quote these tables; regenerate after new evidence.
"""
from __future__ import annotations

import glob
import json
import os

from . import splits, stats

R = splits.ROOT
G = os.path.join(R, "reports", "generated")


def load(p):
    p = os.path.join(R, p)
    return json.load(open(p)) if os.path.exists(p) else None


def pct(x):
    return f"{100 * x:.1f}%"


def eval_table(summ, title):
    lines = [f"### {title}", "", "| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |",
             "|---|---|---:|---|---|---|"]
    for r in summ:
        cond = "clean" if r["level"] == 0 else f"{r['corruption']} {100 * r['level']:g}%"
        ci = f"{pct(r['success'])} [{pct(r['ci95'][0])}, {pct(r['ci95'][1])}]"
        vs = f"+{r['gains']}/−{r['losses']} vs {r['vs_ref']}" if "gains" in r else "reference"
        p = f"{r['mcnemar_p']:.2g} ({r.get('mcnemar_p_holm', float('nan')):.2g})" if "gains" in r else ""
        lines.append(f"| {r['agent']} | {cond} | {r['wins']}/{r['n']} | {ci} | {vs} | {p} |")
    return "\n".join(lines) + "\n"


def main():
    os.makedirs(G, exist_ok=True)
    out = {}
    for p in sorted(glob.glob(os.path.join(R, "evidence", "metrics", "eval_*.json"))):
        d = json.load(open(p))
        name = os.path.splitext(os.path.basename(p))[0]
        out[name] = eval_table(d["summary"], f"{name} (split {d['suite']}, seeds {d['seeds'][0]}..{d['seeds'][1]})")
    open(os.path.join(G, "EVALUATIONS.md"), "w", encoding="utf-8").write("\n".join(out.values()))
    fb = load("evidence/metrics/filter_budget.json")
    if fb:
        L = ["| Policy | World | Noise | Filter | State B | Wins/256 | Gate episodes | Recall | False-positive rate |",
             "|---|---|---:|---|---:|---:|---:|---:|---:|"]
        for r in fb["results"]:
            L.append(f"| {r['policy']} | {r['variant']} | {100 * r['noise']:g}% | {r['filter']} | {r['filter_state_bytes']:,} | "
                     f"{r['wins']} | {r['gate_episodes']} | {r['recall']:.3f} | {r['fp_rate']:.4f} |")
        open(os.path.join(G, "FILTER_BUDGET.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    par = load("evidence/metrics/runtime_parity.json")
    if par:
        L = ["| Model | Filter | Noise | C mode | Steps | Actions equal | Gates equal | Filtered obs equal | Max abs logit diff | Max abs hidden diff | Traces equal |",
             "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
        for r in par:
            L.append(f"| {os.path.basename(r['model'])} | {r['filter']} | {100 * r['noise']:g}% | {r['c_mode']} | {r['steps']} | {r['action_eq']} | "
                     f"{r['gate_eq']} | {r['obs_eq']} | {r['max_logit_diff']:.2e} | {r['max_hidden_diff']:.2e} | {r['trace_eq']}/{r['episodes']} |")
        open(os.path.join(G, "RUNTIME_PARITY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    ab = load("evidence/ablations/ablation_standard.json")
    if ab:
        L = ["| Mechanism | Arm | Reference | Condition | Ref | Arm | Δ [95% CI] | +/− | p (Holm) | Evidence |", "|---|---|---|---|---:|---:|---|---|---:|---|"]
        for r in ab["rows"]:
            L.append(f"| {r['mechanism']} | {r['arm']} | {r['reference']} | {r['condition']} | {pct(r['ref_success'])} | {pct(r['arm_success'])} | "
                     f"{100 * r['diff']:+.1f} pp [{100 * r['diff_ci95'][0]:+.1f}, {100 * r['diff_ci95'][1]:+.1f}] | +{r['gains']}/−{r['losses']} | "
                     f"{r['mcnemar_p_holm']:.2g} | {r['evidence']} |")
        open(os.path.join(G, "ABLATIONS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    rb = load("evidence/metrics/robustness_public_test.json") or load("evidence/metrics/robustness_validation.json")
    if rb:
        L = [f"Split: {rb['split']}, n={rb['n']} layouts per cell. Mechanism definitions: src/ascent/corruption.py.", "",
             "| Agent | Mechanism | Clean | " + " | ".join(f"{100 * l:g}%" for l in rb["levels"] if l > 0) + " | AURC |",
             "|---|---|---:|" + "---:|" * (len([l for l in rb["levels"] if l > 0]) + 1)]
        for s in rb["summary"]:
            if s["mechanism"] == "noise":
                continue
            cells = [pct(s["curve"].get(str(float(l)), float("nan"))) for l in rb["levels"] if l > 0]
            L.append(f"| {s['agent']} | {s['mechanism']} | {pct(s['clean'])} | " + " | ".join(cells) + f" | {s['aurc']:.3f} |")
        open(os.path.join(G, "ROBUSTNESS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    mem = load("reports/memory_audit.json")
    if mem:
        L = ["| Model | Filter | File B | Tensor data B | Scales B | Container overhead B | Packed weight RAM B | FP32 weight RAM B | Neural state B | Scratch B | Filter B | Declared agent B | Exe B | Peak working set B |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in mem:
            pk = r["9_runtime_weight_ram_packed_bytes"]
            L.append(f"| {os.path.basename(r['model'])} | {r['filter']} | {r['1_serialized_model_bytes']:,} | {r['2_packed_tensor_bytes']:,} | "
                     f"{r['3_quantisation_metadata_bytes']:,} | {r['3b_container_overhead_bytes']:,} | {pk if pk is None else f'{pk:,}'} | "
                     f"{r['9b_runtime_weight_ram_fp32_bytes']:,} | {r['4_persistent_neural_state_bytes']:,} | {r['8_activation_scratch_bytes_c']:,} | "
                     f"{r['6_filter_memory_bytes']:,} | {r['declared_agent_bytes']['value']:,} | {r['13_executable_bytes']:,} | "
                     f"{r['15_peak_process']['peak_working_set_bytes']:,} |")
        open(os.path.join(G, "MEMORY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    # Pareto data (public test clean success vs file bytes)
    pt = load("evidence/metrics/eval_public_test_final.json")
    if pt:
        sizes = {a["spec"]: a for a in pt["agents"]}
        pts = []
        for r in pt["summary"]:
            if r["level"] != 0 or "+" in r["agent"] or r["agent"] not in sizes or "model_bytes" not in sizes[r["agent"]]:
                continue
            a = sizes[r["agent"]]
            lab = {"teacher": "PICO-1 teacher", "student": "Argon student"}.get(r["agent"], os.path.splitext(os.path.basename(r["agent"]))[0])
            pts.append({"label": lab, "bytes": a["model_bytes"], "success": r["success"], "split": "public_test",
                        "kind": "baseline" if r["agent"] in ("teacher", "student") else "ascent"})
        json.dump({"points": pts, "caption": f"Clean success on the frozen public test split ({pt['summary'][0]['n']} layouts) "
                   "against exact serialized model bytes (log scale). Dashed lines: 512, 1,000, 2,500 and 5,000 B budgets."},
                  open(os.path.join(R, "evidence", "metrics", "pareto.json"), "w"), indent=1)
        L = ["| Model | File bytes | KiB | Clean success (public test) |", "|---|---:|---:|---|"]
        for p in sorted(pts, key=lambda p: p["bytes"]):
            L.append(f"| {p['label']} | {p['bytes']:,} | {p['bytes'] / 1024:.2f} | {pct(p['success'])} |")
        open(os.path.join(G, "PARETO.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote", sorted(os.listdir(G)))


if __name__ == "__main__":
    main()
