#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Report subscription headroom for the four routed models.

Reads live quota from each subscription on this machine:

  claude   Claude Code (Max): api.anthropic.com/api/oauth/usage with the
           OAuth token in ~/.claude/.credentials.json (read-only, never printed)
  codex    Codex (ChatGPT plan): `codex app-server`, account/rateLimits/read
  agy      Antigravity: `agy usage` (two pools: Gemini, and Claude+GPT)

For every window it computes pace = remaining share / share of the window
still to run. Pace above 1 means the pool is under-used for this point in the
window (quota will expire unspent): route more work there. Below 1 means it
is being spent faster than it refills: route away.

Results are cached for --max-age seconds in ~/.cache/agent-router/quota.json
so many agents can ask without hammering the services.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

CACHE = Path.home() / ".cache" / "agent-router" / "quota.json"
WEEK = 7 * 24 * 60
FIVE_HOURS = 5 * 60

# model -> list of (harness, pool, extra window filter)
MODELS = [
    ("fable-5.2", "claude", "claude", "Fable"),
    ("opus-5.5", "claude", "claude", None),
    ("opus-5.5", "agy", "agy-claude-gpt", None),
    ("astra-6.3", "codex", "codex", None),
    ("neon-4", "agy", "agy-gemini", None),
]


def iso_to_epoch(s: str | None) -> float | None:
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def window(name, used_pct, resets_at, minutes, scope=None):
    return {
        "name": name,
        "scope": scope,
        "used_pct": float(used_pct),
        "resets_at": resets_at,
        "window_minutes": minutes,
    }


def fetch_claude() -> list[dict]:
    creds = json.loads((Path.home() / ".claude" / ".credentials.json").read_text())
    oauth = creds["claudeAiOauth"]
    if oauth.get("expiresAt", 0) / 1000 < time.time():
        raise RuntimeError(
            "Claude OAuth token expired; any running `claude` session refreshes it"
        )
    req = urllib.request.Request(
        "https://api.anthropic.com/api/oauth/usage",
        headers={
            "Authorization": f"Bearer {oauth['accessToken']}",
            "anthropic-beta": "oauth-2025-04-20",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    out = []
    for lim in data.get("limits") or []:
        kind = lim.get("kind", "")
        minutes = FIVE_HOURS if "five" in kind or lim.get("group") == "session" else WEEK
        scope = ((lim.get("scope") or {}).get("model") or {}).get("display_name")
        out.append(
            window(
                "5h" if minutes == FIVE_HOURS else "weekly",
                lim.get("percent_precise", lim.get("percent", 0)),
                iso_to_epoch(lim.get("resets_at")),
                minutes,
                scope,
            )
        )
    if not any(w["window_minutes"] == FIVE_HOURS for w in out) and data.get("five_hour"):
        fh = data["five_hour"]
        out.append(window("5h", fh["utilization"], iso_to_epoch(fh.get("resets_at")), FIVE_HOURS))
    if not out and data.get("seven_day"):
        sd = data["seven_day"]
        out.append(window("weekly", sd["utilization"], iso_to_epoch(sd.get("resets_at")), WEEK))
    if not out:
        raise RuntimeError("usage response had no limits")
    return out


def fetch_codex() -> list[dict]:
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"clientInfo": {"name": "agent-router-quota", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "account/rateLimits/read"},
    ]
    proc = subprocess.Popen(
        ["codex", "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, text=True,
    )
    try:
        assert proc.stdin and proc.stdout
        proc.stdin.write("".join(json.dumps(m) + "\n" for m in msgs))
        proc.stdin.flush()
        deadline = time.time() + 20
        result = None
        while time.time() < deadline:
            line = proc.stdout.readline()
            if not line:
                break
            msg = json.loads(line)
            if msg.get("id") == 2:
                if "error" in msg:
                    raise RuntimeError(f"codex app-server: {msg['error']}")
                result = msg["result"]
                break
    finally:
        proc.kill()
        proc.wait()
    if result is None:
        raise RuntimeError("codex app-server gave no rate-limit reply")
    rl = result["rateLimits"]
    out = []
    for key in ("primary", "secondary"):
        w = rl.get(key)
        if w:
            mins = w.get("windowDurationMins") or WEEK
            out.append(window("5h" if mins <= FIVE_HOURS else "weekly",
                              w["usedPercent"], w.get("resetsAt"), mins))
    if rl.get("rateLimitReachedType"):
        out.append(window("reached", 100, None, WEEK))
    return out


def fetch_agy() -> dict[str, list[dict]]:
    text = subprocess.run(
        ["agy", "usage"], capture_output=True, text=True, timeout=60, check=True
    ).stdout
    pools: dict[str, list[dict]] = {}
    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) < 3 or not parts[2].rstrip("%").isdigit():
            continue
        group, label, pct = parts[0], parts[1], parts[2]
        pool = "agy-gemini" if group.lower().startswith("gemini") else "agy-claude-gpt"
        five = "five" in label.lower()
        pools.setdefault(pool, []).append(
            window("5h" if five else "weekly", 100 - int(pct.rstrip("%")),
                   iso_to_epoch(parts[3] if len(parts) > 3 else None),
                   FIVE_HOURS if five else WEEK)
        )
    if not pools:
        raise RuntimeError(f"could not parse `agy usage` output: {text[:200]!r}")
    return pools


def collect() -> dict:
    pools: dict[str, dict] = {}
    for name, fn in (("claude", fetch_claude), ("codex", fetch_codex)):
        try:
            pools[name] = {"windows": fn()}
        except Exception as e:  # noqa: BLE001 - report per pool, keep going
            pools[name] = {"error": str(e)}
    try:
        for name, wins in fetch_agy().items():
            pools[name] = {"windows": wins}
    except Exception as e:  # noqa: BLE001
        pools["agy-gemini"] = pools["agy-claude-gpt"] = {"error": str(e)}
    return {"fetched_at": time.time(), "pools": pools}


def assess(windows: list[dict], scope: str | None, now: float) -> dict:
    """Return pace and verdict for the windows that apply to a model."""
    relevant = [w for w in windows if w["scope"] in (None, scope)]
    weekly_pace, worst_5h, weekly_left = None, None, 100.0
    for w in relevant:
        remaining = max(0.0, 100 - w["used_pct"])
        if w["window_minutes"] <= FIVE_HOURS:
            worst_5h = remaining if worst_5h is None else min(worst_5h, remaining)
            continue
        weekly_left = min(weekly_left, remaining)
        if w["resets_at"]:
            left = max(0.0, w["resets_at"] - now) / (w["window_minutes"] * 60)
        else:
            left = 1.0  # untouched window: no reset clock yet
        pace = (remaining / 100) / max(left, 0.02)
        weekly_pace = pace if weekly_pace is None else min(weekly_pace, pace)
    if weekly_left < 5 or (worst_5h is not None and worst_5h < 5):
        verdict = "blocked"
    elif worst_5h is not None and worst_5h < 15:
        verdict = "cooling"  # 5-hour window nearly spent: short tasks only
    elif weekly_left < 15 or (weekly_pace is not None and weekly_pace < 0.7):
        verdict = "conserve"
    elif weekly_pace is not None and weekly_pace >= 1.3:
        verdict = "spend"
    else:
        verdict = "ok"
    return {
        "verdict": verdict,
        "weekly_pace": None if weekly_pace is None else round(weekly_pace, 2),
        "weekly_left_pct": round(weekly_left, 1),
        "five_hour_remaining_pct": worst_5h,
    }


RANK = {"spend": 0, "ok": 1, "conserve": 2, "cooling": 3, "unknown": 4, "blocked": 5}


def report(data: dict) -> list[dict]:
    now = time.time()
    rows = []
    for model, harness, pool, scope in MODELS:
        p = data["pools"].get(pool, {"error": "pool missing"})
        if "error" in p:
            row = {"verdict": "unknown", "weekly_pace": None, "weekly_left_pct": None,
                   "five_hour_remaining_pct": None, "error": p["error"]}
        else:
            row = assess(p["windows"], scope, now)
        rows.append({"model": model, "harness": harness, "pool": pool, **row})
    rows.sort(key=lambda r: (RANK[r["verdict"]], -(r["weekly_pace"] or 0)))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print JSON (rows plus raw windows)")
    ap.add_argument("--refresh", action="store_true", help="ignore the cache")
    ap.add_argument("--max-age", type=int, default=600,
                    help="seconds a cached reading stays valid (default 600)")
    args = ap.parse_args()

    data = None
    if not args.refresh and CACHE.exists():
        cached = json.loads(CACHE.read_text())
        if time.time() - cached.get("fetched_at", 0) < args.max_age:
            data = cached
    if data is None:
        data = collect()
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(data))

    rows = report(data)
    if all(r["verdict"] == "unknown" for r in rows):
        print("error: no subscription could be read:", file=sys.stderr)
        for r in rows:
            print(f"  {r['pool']}: {r.get('error')}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"fetched_at": data["fetched_at"], "rows": rows,
                          "pools": data["pools"]}, indent=2))
        return 0

    age = int(time.time() - data["fetched_at"])
    print(f"quota read {age}s ago; pace >1 = under-used (route here), <1 = over-used\n")
    print(f"{'model':<10} {'harness':<7} {'verdict':<9} {'pace':>5} {'week%':>6} {'5h left%':>9}")
    for r in rows:
        pace = "-" if r["weekly_pace"] is None else f"{r['weekly_pace']:.2f}"
        left = "-" if r["weekly_left_pct"] is None else f"{r['weekly_left_pct']:.0f}"
        fh = "-" if r["five_hour_remaining_pct"] is None else f"{r['five_hour_remaining_pct']:.0f}"
        line = f"{r['model']:<10} {r['harness']:<7} {r['verdict']:<9} {pace:>5} {left:>6} {fh:>9}"
        if r.get("error"):
            line += f"  ({r['error']})"
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
