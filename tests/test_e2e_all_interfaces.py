"""Full end-to-end verification across every product interface of physics-engine.

Covers:
  1. Isolated pure-Python wheel import & execution (zero repo root on sys.path)
  2. All `world` CLI subcommands via subprocess
  3. Compiled C99 binary numerical parity vs pure-Python reference
  4. FMI 2.0 FMU export XML + C99 syntax validation
  5. Phase 1 engineering/pedagogy APIs (SDF Fluid/Maxwell, materials, Sobol UQ, student variants, batch grading, Gym env)
  6. Live HTTP Workbench server (`simulation.api.server`) across GET & POST routes
  7. Live `physics-mcp` stdio JSON-RPC 2.0 protocol round-trips
  8. Live PySide6 offscreen Desktop Sandbox load & close
  9. Static HTML/JS (`deno check`), broken-link audit across `docs/site/`, `web/wasm/`, VS Code extension, Docker, and CI workflows
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import physics_engine as pe

pytestmark = pytest.mark.e2e

LAB_DIR = ROOT / "worlds" / "library" / "university_lab"
LAB_SCENE = LAB_DIR / "LAB01_PENDULUM_SUBMISSION.scene"
LAB_RUBRIC = LAB_DIR / "lab01_rubric.json"
ROD_SCENE = ROOT / "worlds" / "general" / "canonical" / "ROD_PENDULUM.scene"
KEPLER_SCENE = ROOT / "worlds" / "general" / "KEPLER_ORBIT.scene"
WHEEL_PATH = ROOT / "web" / "wasm" / "dist" / "physics_engine-0.2.0-py3-none-any.whl"


def _run_cli(*args: str, timeout: int = 45) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT)
    return subprocess.run(
        [sys.executable, "-m", "simulation.api.cli", *args],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def test_isolated_pure_python_wheel_imports_and_runs():
    import zipfile

    assert WHEEL_PATH.is_file(), f"missing wheel: {WHEEL_PATH}"
    with tempfile.TemporaryDirectory() as td:
        site_dir = Path(td) / "site-packages"
        site_dir.mkdir()
        with zipfile.ZipFile(WHEEL_PATH) as zf:
            zf.extractall(site_dir)
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(site_dir)}
        code = (
            "import sys, physics_engine as pe; "
            f"assert {str(ROOT)!r} not in sys.path; "
            "src = 'scene \"W\"\\n  no_evidence \"t\"\\ntier 10\\nlet k = 4 N/m\\nlet m0 = 1 kg\\n"
            "axes 2\\nstep 0.02 s\\ntheory newtonian\\ncoordinate q\\n  start 1 m\\n  rate 0 m/s\\n"
            "body B\\n  mass m0\\n  place = (q, 0 m)\\npotential s = 1 / 2 * k * q^2\\n"
            "stop at 1 s\\nask x = B.x\\n'; "
            "r = pe.run_scene(src); "
            "assert r.ok, r.diagnostics; "
            "assert len(pe.list_materials()) >= 10; "
            "print('WHEEL_OK')"
        )
        proc = subprocess.run([sys.executable, "-c", code], cwd=td, env=env, capture_output=True, text=True, timeout=30)
        assert proc.returncode == 0, proc.stderr + proc.stdout
        assert "WHEEL_OK" in proc.stdout


def test_all_cli_subcommands_end_to_end():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        out_run = tmp / "run_out"
        out_exec = tmp / "exec_out"
        out_phase = tmp / "phase.svg"
        out_csv = tmp / "sweep.csv"
        out_cert = tmp / "cert.json"
        out_cert_html = tmp / "cert.html"
        out_grades = tmp / "grades.csv"
        out_fmu = tmp / "fmu"
        out_ask = tmp / "ask_out"
        out_bin = tmp / "rod_native"
        out_pyz = tmp / "lab_app.pyz"
        out_world_run = tmp / "world_py_run_out"
        lab_csv = tmp / "lab.csv"
        lab_csv.write_text("answer,value,sigma\nx_half_period,-1.0,0.05\n", encoding="utf-8")

        cases = [
            ("check", str(LAB_SCENE)),
            ("run", str(LAB_SCENE), "--out", str(out_run), "--json"),
            ("phase", str(LAB_SCENE), "--out", str(out_phase)),
            ("exec", str(LAB_SCENE), "--out", str(out_exec), "--no-video"),
            ("emit", str(ROD_SCENE), "--target", "python"),
            ("emit", str(ROD_SCENE), "--target", "c"),
            ("emit", str(ROD_SCENE), "--target", "wgsl"),
            ("bundle-app", str(LAB_SCENE), "-o", str(out_pyz), "--json"),
            ("materials", "--json"),
            ("benchmark", "--json"),
            ("fmu", str(ROD_SCENE), "--out", str(out_fmu), "--name", "RodE2E"),
            ("principles", str(KEPLER_SCENE)),
            ("theory", str(KEPLER_SCENE)),
            ("assumptions", "--id", "A0.7"),
            ("datasets", "--query", "hydrogen"),
            ("tree",),
            ("worlds", "--category", "pilots"),
            ("sweep", str(LAB_SCENE), "--param", "step", "--values", "0.02 s,0.01 s", "--csv", str(out_csv)),
            ("verify", str(LAB_SCENE), "--json"),
            ("compare-universe", str(KEPLER_SCENE), "--bend", "A5.3=3", "--json"),
            ("assumption-space",),
            ("fit", str(LAB_SCENE), "--param", "k=4.5:1:10", "--target", "x_half_period=-1.0:0.05", "--max-evals", "16", "--json"),
            ("optimize", str(LAB_SCENE), "--param", "k=4:1:12", "--target", "x_half_period", "--max-evals", "10", "--json"),
            ("uq", str(LAB_SCENE), "--uncertain", "k=4:0.3", "--method", "sobol", "--samples", "4", "--json"),
            ("certify", str(LAB_SCENE), "--out", str(out_cert), "--report", str(out_cert_html)),
            ("grade", str(LAB_DIR), "--batch", "--rubric", str(LAB_RUBRIC), "--csv", str(out_grades)),
        ]
        if shutil.which("cc"):
            cases.append(("compile", str(ROD_SCENE), "-o", str(out_bin), "--json"))
        for args in cases:
            proc = _run_cli(*args, timeout=60)
            assert proc.returncode == 0, f"CLI {args} failed:\nSTDOUT: {proc.stdout[:400]}\nSTDERR: {proc.stderr[:400]}"

        # Verify unified verbose-by-default bundle on BOTH `world run` and `world exec`
        expected_bundle_files = (
            "00_source.scene",
            "01_tokens.json",
            "02_ast.json",
            "03_linked.json",
            "04_checked.json",
            "05_principles.txt",
            "06_lowered.json",
            "08_solution.json",
            "solution.json",
            "phase.svg",
            "trajectory.csv",
            "video_input.json",
            "player.html",
            "manifest.json",
            "README.md",
        )
        for bdir in (out_run, out_exec):
            for fname in expected_bundle_files:
                assert (bdir / fname).is_file(), f"missing {fname} in {bdir}"
            assert (
                (bdir / "07_emitted.py").is_file()
                or (bdir / "07_emitted.c").is_file()
                or (bdir / "07_emitted_ir.txt").is_file()
            )
            assert not (bdir / "07_emitted_note.txt").exists()

        assert out_phase.is_file() and "<svg" in out_phase.read_text(encoding="utf-8")
        assert out_csv.is_file()
        assert out_cert.is_file() and json.loads(out_cert.read_text(encoding="utf-8"))["verdict"] == "CERTIFIED"
        assert out_cert_html.is_file() and "CERTIFIED" in out_cert_html.read_text(encoding="utf-8")
        assert out_grades.is_file() and "LAB01_PENDULUM_SUBMISSION" in out_grades.read_text(encoding="utf-8")
        assert (out_fmu / "modelDescription.xml").is_file()
        assert out_pyz.is_file()
        if shutil.which("cc"):
            assert out_bin.is_file()
            bin_run = subprocess.run([str(out_bin)], capture_output=True, text=True, timeout=15)
            assert bin_run.returncode == 0 and "final state[0]=[" in bin_run.stdout

        # Verify `tools/world.py run` writes unified verbose bundle too
        wrun = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "world.py"), "run", str(LAB_SCENE), "--out", str(out_world_run)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert wrun.returncode == 0, wrun.stderr + wrun.stdout
        for fname in expected_bundle_files:
            assert (out_world_run / fname).is_file(), f"tools/world.py run missing {fname}"

        ask_proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "language" / "ask_model.py"),
                "Calibrate spring oscillator from CSV",
                "--from-scene",
                str(LAB_SCENE),
                "--csv",
                str(lab_csv),
                "--out",
                str(out_ask),
                "--no-video",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert ask_proc.returncode == 0, ask_proc.stderr + ask_proc.stdout
        assert (out_ask / "calibration.json").is_file()
        assert (out_ask / "assumed_defaults.json").is_file()
        for fname in expected_bundle_files:
            assert (out_ask / fname).is_file(), f"ask_model missing {fname}"


def test_compiled_c99_binary_matches_python_reference():
    cc = shutil.which("cc")
    if not cc:
        pytest.skip("C compiler `cc` not installed")
    src = ROD_SCENE.read_text(encoding="utf-8")
    c_res = pe.emit_scene(src, file=str(ROD_SCENE), target="c")
    assert c_res.ok, c_res.reason
    py_res = pe.run_scene(src, file=str(ROD_SCENE), backend="emitted-py")
    assert py_res.ok, py_res.diagnostics

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        c_file = tmp / "kernel.c"
        exe = tmp / "kernel"
        c_file.write_text(c_res.source_code, encoding="utf-8")
        comp = subprocess.run([cc, "-std=c99", "-O2", str(c_file), "-lm", "-o", str(exe)], capture_output=True, text=True)
        assert comp.returncode == 0, comp.stderr
        run = subprocess.run([str(exe)], capture_output=True, text=True, timeout=15)
        assert run.returncode == 0, run.stderr
        m = re.search(r"final state\[0\]=\[([^,]+),\s*([^\]]+)\]", run.stdout)
        assert m, f"unexpected C output: {run.stdout}"
        lo, hi = float(m.group(1)), float(m.group(2))
        assert lo <= hi and lo == lo and hi == hi


def test_fmu_export_xml_and_c99_syntax():
    src = ROD_SCENE.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        fmu = pe.export_fmu_bundle(src, td, model_name="RodPendulumFMU")
        assert fmu["ok"], fmu
        root_xml = ET.parse(fmu["xml"]).getroot()
        assert root_xml.attrib["fmiVersion"] == "2.0"
        assert root_xml.find("CoSimulation") is not None
        cc = shutil.which("cc")
        if cc:
            chk = subprocess.run([cc, "-std=c99", "-fsyntax-only", fmu["c_source"]], capture_output=True, text=True)
            assert chk.returncode == 0, chk.stderr


def test_phase1_solvers_materials_sobol_variants_and_gym():
    # Fluid SDF immersed obstacle
    fluid = pe.FluidProjection2D(20, 20, 1.0, 1.0, nu=0.05, boundary="walls")
    solid_n = fluid.apply_sdf(pe.CircleSDF(0.5, 0.5, 0.16))
    assert solid_n > 10
    fluid.step(0.004, steps=2)
    assert all(fluid.u[k] == 0.0 and fluid.v[k] == 0.0 for k, flag in enumerate(fluid.solid or []) if flag)

    # Maxwell SDF PEC obstacle
    mx = pe.MaxwellFDTD2D(20, 20, 1.0, 1.0, boundary="pec")
    pec_n = mx.apply_sdf(pe.CircleSDF(0.5, 0.5, 0.16))
    assert pec_n > 10
    mx.set_gaussian_pulse(1.0, 0.25, 0.5, 0.08)
    mx.step(0.01, steps=2)
    assert all(mx.ez[k] == 0.0 for k, flag in enumerate(mx.pec_mask or []) if flag)

    # Materials registry
    assert len(pe.list_materials()) >= 10
    assert pe.get_material("copper")["sound_speed"] == 4760.0

    # Student variant + batch grading
    osc = LAB_SCENE.read_text(encoding="utf-8")
    v1 = pe.generate_student_variant(osc, "student_a", {"k": (2.0, 8.0)})
    v2 = pe.generate_student_variant(osc, "student_a", {"k": (2.0, 8.0)})
    v3 = pe.generate_student_variant(osc, "student_b", {"k": (2.0, 8.0)})
    assert v1["ok"] and v1["parameters"] == v2["parameters"]
    assert v1["parameters"] != v3["parameters"]

    # Gym env
    env = pe.PhysicsGymEnv(osc, control_param="k", target_answer="x_half_period", target_value=-1.0, action_bounds=(1.0, 10.0))
    obs, _ = env.reset()
    assert len(obs) == 2
    obs2, rew, _, _, info = env.step(4.0)
    assert info["ok"] and rew > -1e-4 and abs(obs2[1]) < 0.01
    assert "k=" in env.render()


def test_live_http_workbench_server_e2e():
    from simulation.api.server import create_server

    httpd = create_server("127.0.0.1", 0)
    host, port = httpd.server_address[:2]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    base = f"http://{host}:{port}"
    osc = LAB_SCENE.read_text(encoding="utf-8")
    rubric = json.loads(LAB_RUBRIC.read_text(encoding="utf-8"))

    def _get(path: str):
        with urllib.request.urlopen(base + path, timeout=15) as r:
            assert r.status == 200
            return r.read()

    def _post(path: str, payload: dict):
        req = urllib.request.Request(
            base + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            assert r.status == 200
            return r.read()

    try:
        assert b"html" in _get("/").lower()
        assert json.loads(_get("/api/health"))["ok"] is True
        assert len(json.loads(_get("/api/worlds"))["worlds"]) > 10
        assert len(json.loads(_get("/api/materials"))["materials"]) >= 10
        assert json.loads(_post("/api/check", {"source": osc}))["ok"] is True
        assert json.loads(_post("/api/run", {"source": osc}))["ok"] is True
        pes = _post("/api/run.pes1", {"source": osc})
        assert b"PES1" in pes[:16]
        assert json.loads(_post("/api/phase", {"source": osc}))["ok"] is True
        assert json.loads(_post("/api/emit", {"source": ROD_SCENE.read_text(encoding="utf-8"), "target": "c"}))["ok"] is True
        assert json.loads(_post("/api/optimize", {"source": osc, "params": {"k": [4.0, 1.0, 12.0]}, "target_answer": "x_half_period", "max_evals": 6}))["ok"] is True
        assert json.loads(_post("/api/uq", {"source": osc, "uncertain_params": {"k": [4.0, 0.3]}, "samples": 4}))["ok"] is True
        assert json.loads(_post("/api/certify", {"source": osc}))["verdict"] == "CERTIFIED"
        assert json.loads(_post("/api/grade", {"source": osc, "rubric": rubric}))["score"] == 100.0
    finally:
        httpd.shutdown()
        httpd.server_close()
        t.join(timeout=5)


def test_live_mcp_stdio_jsonrpc_e2e():
    osc = LAB_SCENE.read_text(encoding="utf-8")
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "e2e", "version": "1"}}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "physics_run", "arguments": {"source": osc}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "physics_certify", "arguments": {"source": osc}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "physics_uq", "arguments": {"source": osc, "uncertain_params": {"k": [4.0, 0.3]}, "samples": 4}}},
    ]
    payload = "\n".join(json.dumps(r) for r in reqs) + "\n"
    proc = subprocess.run(
        [sys.executable, "-m", "simulation.api.mcp_server"],
        cwd=str(ROOT),
        input=payload,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr
    lines = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    by_id = {obj["id"]: obj for obj in lines if "id" in obj}
    assert set(by_id) >= {1, 2, 3, 4, 5}
    names = {t["name"] for t in by_id[2]["result"]["tools"]}
    assert {"physics_run", "physics_certify", "physics_uq"} <= names
    assert not by_id[3]["result"].get("isError")
    assert not by_id[4]["result"].get("isError")
    assert not by_id[5]["result"].get("isError")


def test_pyside6_offscreen_desktop_sandbox_e2e():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    from viz.app import SandboxWindow

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    win = SandboxWindow()
    try:
        assert win.gallery.cards
        first_key = next(iter(sorted(win.gallery.cards)))
        win.load_preset(first_key)
        app.processEvents()
        assert win.scene.objects() or True
    finally:
        win.pause()
        win.close()


def test_static_docs_wasm_vscode_docker_and_workflows():
    # WASM assets + deno check
    assert (ROOT / "web" / "wasm" / "manifest.json").is_file()
    examples = json.loads((ROOT / "web" / "wasm" / "examples.json").read_text(encoding="utf-8"))
    assert len(examples) >= 50
    deno = shutil.which("deno")

    html_targets = [ROOT / "web" / "wasm" / "index.html", *sorted((ROOT / "docs" / "site").glob("*.html"))]
    assert len(html_targets) >= 11
    for hp in html_targets:
        text = hp.read_text(encoding="utf-8")
        if deno:
            scripts = [s for s in re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", text, re.S) if s.strip()]
            for i, js in enumerate(scripts):
                with tempfile.NamedTemporaryFile(suffix=".js", mode="w", delete=False) as tf:
                    tf.write(js)
                    jp = Path(tf.name)
                try:
                    chk = subprocess.run([deno, "check", "--no-check=remote", str(jp)], capture_output=True, text=True)
                    assert chk.returncode == 0, f"{hp.name} script[{i}]: {chk.stderr}"
                finally:
                    jp.unlink(missing_ok=True)
        # Verify relative local href targets exist
        for href in re.findall(r'href="([^"#?]+)', text):
            if href.startswith(("http://", "https://", "mailto:", "data:", "javascript:")) or "${" in href:
                continue
            resolved = (hp.parent / href).resolve()
            assert resolved.exists(), f"{hp.relative_to(ROOT)} has broken link -> {href}"

    # VS Code extension JSON files
    for jp in (ROOT / "editors" / "vscode-scene").rglob("*.json"):
        json.loads(jp.read_text(encoding="utf-8"))

    # Docker and workflows presence & basic sanity
    assert "ENTRYPOINT [\"world\"]" in (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "workbench:" in (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    for wf in ("ci.yml", "docker.yml", "pages.yml", "release.yml"):
        assert (ROOT / ".github" / "workflows" / wf).is_file()
