#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Open a design page in a headless browser, use every control, and report what breaks.

At each width the probe clicks every button, picks every option and moves every
slider in <main>, and after each one looks for:

  - script errors and console errors
  - the page scrolling sideways
  - SVG text that falls outside its drawing
  - text that spills out of a button, a node or a tag
  - boxes of one lanes figure that overlap, an arrow that runs behind a box,
    and lane text that sits under a box
  - a bundled font that failed to load

It takes no screenshots and judges nothing about how the page looks. Exit 1 if
anything was found at any width.

The browser is Playwright's Chromium. If none is installed for this Playwright
version, the probe uses any Chromium under $PLAYWRIGHT_BROWSERS_PATH, or pass
--channel to use an installed browser (chrome, msedge).
"""

import argparse
import os
import sys
from pathlib import Path

from playwright.sync_api import Browser, Error, Playwright, sync_playwright

USE_EVERY_CONTROL = """
async () => {
  const found = new Map(), main = document.querySelector('main') || document.body;
  const name = el => (el.id ? '#' + el.id : el.getAttribute('data-step') || el.getAttribute('data-thing') || el.textContent.trim().slice(0, 40) || el.tagName.toLowerCase());
  const hit = (p, q) => p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1;
  const note = (what, after) => { if (!found.has(what)) found.set(what, after); };
  const look = after => {
    const root = document.documentElement;
    if (root.scrollWidth > root.clientWidth + 1) note(`the page scrolls sideways: ${root.scrollWidth}px of content in ${root.clientWidth}px`, after);
    for (const svg of main.querySelectorAll('svg:not(.wires)')) {
      const r = svg.getBoundingClientRect();
      if (!r.width) continue;
      for (const t of svg.querySelectorAll('text')) {
        const q = t.getBoundingClientRect();
        if (q.width && (q.right > r.right + 1 || q.left < r.left - 1)) note(`SVG text falls outside its drawing: "${t.textContent}"`, after);
      }
    }
    for (const el of main.querySelectorAll('button, [role=button], .node, .tag')) {
      if (el.clientWidth && el.scrollWidth > el.clientWidth + 1) note(`text spills out of ${name(el)}`, after);
    }
    for (const fig of main.querySelectorAll('.lanes:not(.list)')) {
      const boxes = [...fig.querySelectorAll('.node, .thing')].map(n => [name(n), n.getBoundingClientRect()]);
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
        if (hit(boxes[i][1], boxes[j][1])) note(`boxes overlap: ${boxes[i][0]} and ${boxes[j][0]}`, after);
      }
      const o = fig.getBoundingClientRect();
      for (const path of fig.querySelectorAll('svg.wires > path')) {
        const pts = (path.getAttribute('d').match(/-?[\d.]+ -?[\d.]+/g) || []).map(p => p.split(' ').map(Number));
        for (let i = 1; i < pts.length; i++) {
          const [x1, y1] = pts[i - 1], [x2, y2] = pts[i];
          const seg = { left: Math.min(x1, x2) + o.left - 1, right: Math.max(x1, x2) + o.left + 1, top: Math.min(y1, y2) + o.top - 1, bottom: Math.max(y1, y2) + o.top + 1 };
          for (const [n, q] of boxes) if (hit(seg, q)) note(`an arrow runs behind ${n}`, after);
        }
      }
      for (const label of fig.querySelectorAll('.lane b, .lane small')) {
        const range = document.createRange();
        range.selectNodeContents(label);
        const q = range.getBoundingClientRect();
        for (const [n, p] of boxes) if (q.width && hit(q, p)) note(`lane text "${label.textContent.trim().slice(0, 30)}" sits under ${n}`, after);
      }
    }
  };
  const pause = () => new Promise(r => setTimeout(r, 15));
  let used = 0;
  look('loading');
  for (const el of main.querySelectorAll('button, [role=button], input[type=checkbox], input[type=radio], summary')) {
    if (el.disabled || el.matches('[data-go=play]')) continue;
    el.dispatchEvent(new MouseEvent('click', { bubbles: true })); used++; await pause(); look('clicking ' + name(el));
  }
  for (const el of main.querySelectorAll('input[type=range]')) for (const v of [el.min, el.max]) {
    el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); used++; await pause(); look(`setting ${name(el)} to ${v}`);
  }
  for (const el of main.querySelectorAll('select')) for (const o of el.options) {
    el.value = o.value; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); used++; await pause(); look(`choosing ${o.value} in ${name(el)}`);
  }
  await document.fonts.ready;
  for (const f of document.fonts) if (f.status === 'error') note(`font failed to load: ${f.family}`, 'loading');
  return { used, found: [...found] };
}
"""


def launch(p: Playwright, channel: str | None) -> Browser:
    if channel:
        return p.chromium.launch(channel=channel)
    try:
        return p.chromium.launch()
    except Error as first:
        roots = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), str(Path.home() / ".cache/ms-playwright")]
        for root in filter(None, roots):
            for exe in sorted(Path(root).expanduser().glob("chromium-*/chrome-linux*/chrome"), reverse=True):
                try:
                    return p.chromium.launch(executable_path=str(exe))
                except Error:
                    continue
        sys.exit(
            "no browser to run: " + str(first).splitlines()[0] + "\n"
            "Install one with `uv run --with playwright playwright install chromium`, point "
            "PLAYWRIGHT_BROWSERS_PATH at a folder that has one, or pass --channel chrome or --channel msedge."
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", help="a URL, or a path to the page's folder or its index.html")
    parser.add_argument("--widths", default="1440,1024,390", help="viewport widths to try, in pixels (default: %(default)s)")
    parser.add_argument("--channel", help="use an installed browser instead of Playwright's: chrome or msedge")
    args = parser.parse_args()

    url = args.page
    if "://" not in url:
        path = Path(url).expanduser().resolve()
        path = path / "index.html" if path.is_dir() else path
        if not path.is_file():
            sys.exit(f"{path} does not exist: pass a URL, the page's folder, or its index.html")
        url = path.as_uri()
    try:
        widths = [int(w) for w in args.widths.split(",")]
    except ValueError:
        sys.exit(f"--widths takes whole numbers separated by commas, not {args.widths!r}")

    failed = False
    with sync_playwright() as p:
        browser = launch(p, args.channel)
        for width in widths:
            page = browser.new_page(viewport={"width": width, "height": 900})
            errors: list[str] = []
            page.on("console", lambda m, e=errors: e.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda exc, e=errors: e.append(str(exc)))
            try:
                page.goto(url, wait_until="networkidle")
            except Error as exc:
                sys.exit(f"cannot open {url}: {str(exc).splitlines()[0]}")
            result = page.evaluate(USE_EVERY_CONTROL)
            page.wait_for_timeout(50)
            page.close()
            print(f"{width}px: used {result['used']} controls, {len(errors)} errors, {len(result['found'])} problems")
            for text in dict.fromkeys(errors):
                print(f"  ERROR    {text}")
            for what, after in result["found"]:
                print(f"  PROBLEM  {what} (first seen after {after})")
            if result["used"] == 0:
                print("  PROBLEM  no control found in <main>: a design page has figures that respond")
            failed = failed or bool(errors) or bool(result["found"]) or result["used"] == 0
        browser.close()
    print("FAILED" if failed else "ok")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
