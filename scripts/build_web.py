"""Build web/index.html: a single offline file with the JS core, the UI, embedded checkpoints and evidence.

Embedded checkpoints: the PICO-1 teacher (MIT) and every ASCENT model in models/finalists/. The historical student is
NOT embedded (its source repository states no licence); load it with the file picker after `python -m ascent.reproduce`.
Layouts: first 128 layouts of the dev split (never the locked set).
"""
import base64, datetime, glob, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from ascent import splits  # noqa: E402
from ascent.env import GridWorld  # noqa: E402


def layouts(n=128):
    out = []
    for s in splits.seeds("dev", n):
        e = GridWorld(s)
        out.append({"seed": s, "size": e.size, "walls": e.walls.astype(int).tolist(), "start": [int(v) for v in e.start],
                    "res": [[int(a), int(b)] for a, b in sorted(e.res0)], "max_steps": e.max_steps})
    return out


ARCH = """<svg viewBox="0 0 760 330" role="img" aria-label="ASCENT architecture">
<g data-on="env"><rect x="20" y="20" width="150" height="40"/><text x="34" y="45">Environment</text></g>
<g data-on="enc" class="active"><rect x="20" y="90" width="150" height="40"/><text x="34" y="115">Observation (55 bits)</text></g>
<g data-on="filter"><rect x="220" y="90" width="200" height="40"/><text x="234" y="115">ASCE gate + consensus memory</text></g>
<g class="absent"><rect x="220" y="150" width="200" height="40"/><text x="234" y="175">Predictive error correction</text></g>
<g data-on="core"><rect x="470" y="90" width="200" height="40"/><text x="484" y="115">GRU core (PICO v1 / v2)</text></g>
<g class="absent"><rect x="470" y="150" width="200" height="40"/><text x="484" y="175">MPMC predictive memory</text></g>
<g class="absent"><rect x="470" y="210" width="200" height="40"/><text x="484" y="235">Cognitive microcircuits</text></g>
<g data-on="core"><rect x="470" y="270" width="200" height="40"/><text x="484" y="295">Action = argmax logits</text></g>
<line x1="95" y1="60" x2="95" y2="90"/><line x1="170" y1="110" x2="220" y2="110"/><line x1="420" y1="110" x2="470" y2="110"/>
<line x1="570" y1="250" x2="570" y2="270"/><line x1="470" y1="290" x2="95" y2="290"/><line x1="95" y1="290" x2="95" y2="60"/>
</svg>"""


def memory_table():
    p = os.path.join(ROOT, "reports", "memory_audit.json")
    if not os.path.exists(p):
        return "<p>Run <code>python -m ascent.audit_memory</code> to populate this table.</p>"
    rows = json.load(open(p))
    h = ("<table><thead><tr><th>Model</th><th>Filter</th><th>File B</th><th>Packed weight RAM B</th><th>State+scratch B</th>"
         "<th>Filter B</th><th>Declared agent B</th><th>Exe B</th><th>Peak working set B</th></tr></thead><tbody>")
    for r in rows:
        h += (f"<tr><td>{os.path.basename(r['model'])}</td><td>{r['filter']}</td><td>{r['1_serialized_model_bytes']:,}</td>"
              f"<td>{r['9_runtime_weight_ram_packed_bytes'] or r['9b_runtime_weight_ram_fp32_bytes']:,}</td>"
              f"<td>{r['4_persistent_neural_state_bytes'] + r['8_activation_scratch_bytes_c']:,}</td><td>{r['6_filter_memory_bytes']:,}</td>"
              f"<td>{r['declared_agent_bytes']['value']:,}</td><td>{r['13_executable_bytes']:,}</td>"
              f"<td>{r['15_peak_process']['peak_working_set_bytes']:,}</td></tr>")
    return h + ("</tbody></table><p class='cap'>Declared agent bytes = packed weight RAM + recurrent state/scratch + filter "
                "state. Code, descriptors, stack, CRT and I/O are extra; peak working set is the whole C process.</p>")


def main():
    fin = sorted(glob.glob(os.path.join(ROOT, "models", "finalists", "*.pico")))
    labels = json.load(open(os.path.join(ROOT, "models", "finalists", "labels.json"))) if os.path.exists(
        os.path.join(ROOT, "models", "finalists", "labels.json")) else {}
    models = []
    for p in fin:
        nm = os.path.splitext(os.path.basename(p))[0]
        models.append({"label": labels.get(nm, nm), "b64": base64.b64encode(open(p, "rb").read()).decode()})
    models.append({"label": "PICO-1 teacher", "b64": base64.b64encode(
        open(os.path.join(ROOT, "models", "baselines", "pico1_teacher.pico"), "rb").read()).decode()})
    pareto_p = os.path.join(ROOT, "evidence", "metrics", "pareto.json")
    pareto = json.load(open(pareto_p)) if os.path.exists(pareto_p) else {"points": [], "caption": ""}
    data = {"models": models, "layouts": layouts(), "pareto": pareto["points"], "paretoCaption": pareto["caption"],
            "defaultA": 0, "defaultB": len(models) - 1,
            "build": f"built {datetime.date.today().isoformat()} · {len(models)} embedded checkpoints · 128 dev layouts"}
    t = open(os.path.join(ROOT, "web", "src", "index.template.html"), encoding="utf-8").read()
    t = t.replace("__ARCH_SVG__", ARCH).replace("__MEMORY_TABLE__", memory_table())
    t = t.replace("__CORE_JS__", open(os.path.join(ROOT, "web", "src", "core.js"), encoding="utf-8").read())
    t = t.replace("__APP_JS__", open(os.path.join(ROOT, "web", "src", "app.js"), encoding="utf-8").read())
    t = t.replace("__DATA_JSON__", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
    open(os.path.join(ROOT, "web", "index.html"), "w", encoding="utf-8").write(t)
    print("web/index.html", os.path.getsize(os.path.join(ROOT, "web", "index.html")), "bytes,", len(models), "models")


if __name__ == "__main__":
    main()
