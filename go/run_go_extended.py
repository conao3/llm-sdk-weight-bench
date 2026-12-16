import os, subprocess, pathlib, json

BASE = pathlib.Path(__file__).resolve().parent / "frameworks"
env = {**os.environ, "CGO_ENABLED": "0", "GOOS": "linux", "GOARCH": "amd64", "GOWORK": "off"}

FILES = [
    "bare-anthropic-http",
    "handlefunc+slog",
    "handlefunc+fmt",
    "chi-get-typed",
    "gin-typed-no-user-tpl",
    "gin-ctx-set-no-user-tpl",
    "gin-typed-with-html",
    "gin-ctx-set-with-html",
]

results = []
for name in FILES:
    src = BASE / f"{name}.go"
    assert src.exists(), f"missing {src}"
    subprocess.run(["go", "build", "-mod=readonly", "-trimpath", "-buildvcs=false", "-o", f"bin_{name}", f"{name}.go"], cwd=BASE, env=env, check=True)
    subprocess.run(["go", "build", "-mod=readonly", "-trimpath", "-buildvcs=false", "-ldflags=-s -w", "-o", f"bin_{name}_s", f"{name}.go"], cwd=BASE, env=env, check=True)
    sz = (BASE / f"bin_{name}").stat().st_size
    szs = (BASE / f"bin_{name}_s").stat().st_size
    nm = subprocess.check_output(["go", "tool", "nm", "-size", f"bin_{name}"], cwd=BASE, text=True)
    t_cnt = sum(1 for l in nm.splitlines() if len(l.split()) >= 4 and l.split()[2] == "T" and ("openai-go" in l.split()[3] or "anthropic-sdk-go" in l.split()[3]))
    hits = [l.split()[3] for l in nm.splitlines() if len(l.split()) >= 4 and ("(*BetaDreamService).Archive" in l.split()[3] or "(*AudioSpeechService).New" in l.split()[3])]
    results.append({"name": name, "default_bytes": sz, "stripped_bytes": szs, "sdk_t_symbols": t_cnt, "unused_service_hits": len(hits)})
    print(f"{name:24s} | def: {sz:10,d} ({sz/1e6:5.2f} MB) | str: {szs:10,d} ({szs/1e6:5.2f} MB) | T: {t_cnt:5d} | unused: {len(hits)}")

(BASE / "results.json").write_text(json.dumps(results, indent=2) + "\n")
