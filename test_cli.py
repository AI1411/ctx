import os
import subprocess as sp
import tempfile
from pathlib import Path

exe = Path(__file__).resolve().with_name("ctx")


def run(*args, code=0, **opts):
    p = sp.run([exe, *args], capture_output=True, text=True, timeout=10, **opts)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    return p.stdout + p.stderr


with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    sp.check_call(["git", "init", "-q"])
    Path(".env.local").write_text("HIDDEN")
    sp.check_call(["git", "add", ".env.local"])
    Path("x").write_text('token="HIDDEN"\nBearer HIDDEN')
    Path("key").write_text("-----BEGIN PRIVATE KEY-----\nHIDDEN")
    Path("link").symlink_to("x")
    Path("big").write_text("a" * 5000)
    out = run("pack", ".", "--budget", "1k")
    f = Path("context.md")
    old = f.read_text()
    assert (
        "HIDDEN" not in old + out
        and "masked 2" in out
        and "## x" in old
        and "## link" not in old
    )
    run("pack", ".", "--budget", "1", code=2)
    assert old == f.read_text()
    assert "policy" in run("tree", ".", "--tokens")
    Path("tiny").write_text("ok")
    out = run("pack", ".", "--budget", "1k", "--focus", "tiny")
    assert out.index("Full tiny") < out.index("Full x")
    assert len(f.read_bytes()) <= 3000
    run("pack", ".", "--budget", "0", code=2)
    f.unlink()
    f.mkdir()
    run("pack", ".", "--budget", "100", code=1)
    assert f.is_dir() and not list(Path(".").glob(".ctx-*"))
    f.rmdir()
    Path("api.ts").write_text(
        "export function fetchItem(\n id: number\n): {name:string} { /*BODY"
        + "x" * 1000
        + '*/ return {name:"a"} }'
    )
    assert "Signatures api.ts" in run(
        "pack", ".", "--focus", "api.ts", "--budget", "60"
    )
    s = f.read_text()
    assert "id: number" in s and "{name:string};" in s and "BODY" not in s
    assert "Excluded (budget) api.ts" in run("pack", ".", "--budget", "1", code=2)
print("CLI checks passed")

with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    sp.check_call(["git", "init", "-q"])
    Path(".env").write_text("SECRET")
    args = ["pack", ".", "--budget", "1k", "--output", "out.md"]
    assert "No eligible" in run(*args, code=2)
    Path("a").write_text("password=SECRET")
    out = Path("out.md")
    out.write_text("old")
    stamp = out.stat().st_mtime_ns
    s = run(*args, "--dry-run", "--explain", "--focus", "a")
    assert "focus 4" in s and "SECRET" not in s and out.stat().st_mtime_ns == stamp
    s = run(*args, "--quiet")
    assert "masked=1" in s and "Full a" not in s and "old" not in out.read_text()
    assert "Minimum estimate" in run("pack", ".", "--budget", "1", code=2)
