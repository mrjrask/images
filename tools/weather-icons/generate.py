#!/usr/bin/env python3
"""Generate raw weather icons through the Draw Things HTTP API (stdlib only).

Usage: python3 generate.py OUT_DIR [--url http://127.0.0.1:7860] [--only a,b] [--seed 1234]
Uses whatever model Draw Things currently has loaded (FLUX.2 [klein] 4B).
"""
import argparse, base64, json, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompts import all_prompts

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--url", default="http://127.0.0.1:7860")
ap.add_argument("--only", default="")
ap.add_argument("--seed", type=int, default=20261208)
ap.add_argument("--size", type=int, default=1024)
ap.add_argument("--force", action="store_true")
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

try:
    cfg = json.load(urllib.request.urlopen(a.url + "/", timeout=10))
    print("Draw Things current config:", json.dumps({k: cfg.get(k) for k in ("model", "steps", "guidance_scale", "sampler", "loras", "width", "height")}))
except Exception as e:
    print("Could not read config from", a.url, e)

prompts = all_prompts()
names = [n for n in prompts if not a.only or n in a.only.split(",")]
log = []
for i, name in enumerate(names, 1):
    dest = out / f"{name}.png"
    if dest.exists() and not a.force:
        print(f"[{i}/{len(names)}] {name} exists, skipping"); continue
    body = {"prompt": prompts[name], "negative_prompt": "", "width": a.size, "height": a.size,
            "seed": a.seed, "batch_count": 1, "batch_size": 1}
    req = urllib.request.Request(a.url + "/sdapi/v1/txt2img", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t = time.time()
    for attempt in range(3):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600)); break
        except Exception as e:
            print(f"  {name} attempt {attempt+1} failed: {e}"); time.sleep(5)
    else:
        log.append({"name": name, "error": True}); continue
    dest.write_bytes(base64.b64decode(r["images"][0]))
    print(f"[{i}/{len(names)}] {name} {time.time()-t:.0f}s")
    log.append({"name": name, "prompt": prompts[name], "seed": a.seed})
(out / "generation-log.json").write_text(json.dumps(log, indent=1))
print("done", len(log))
