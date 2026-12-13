"""Measure what mounting many MarkdownEditors costs in the browser.

Serves a page with N editors (a report with N text cells), loads it in
headless Chromium a few times per configuration and reports the median time
until every editor is ready, the JS heap after garbage collection and the DOM
node count. Run it with the same environment as the UI tests:

    PYTHONPATH=src python scripts/bench_mount.py --count 30 --runs 5
"""

from __future__ import annotations

import argparse
import statistics
import time

import panel as pn
from playwright.sync_api import sync_playwright

from panel_mde import MarkdownEditor

CELL = """## Section {i}

Revenue grew **12%** on the back of _strong_ demand in region {i}.
See [the dashboard](https://example.com/{i}) for the breakdown.

- Wind output up `8.4 GWh`
- [ ] Follow up with ops
"""

CONFIGS = {
    "baseline (no editors)": None,
    "full": {},
    "compact": {"compact": True},
    "lazy": {"lazy": True},
    "lazy compact": {"lazy": True, "compact": True},
}

READY = {
    None: "() => true",
    False: "(n) => count('.CodeMirror-code') >= n",
    True: "(n) => count('.pnmde-lazy') >= n",
}

COUNT_JS = """
window.count = (selector) => {
  let total = 0
  const walk = (root) => {
    total += root.querySelectorAll(selector).length
    for (const el of root.querySelectorAll('*')) {
      if (el.shadowRoot) walk(el.shadowRoot)
    }
  }
  walk(document)
  return total
}
"""


def app(count, options):
    if options is None:
        return pn.Column(pn.pane.Markdown("empty"))
    return pn.Column(*(
        MarkdownEditor(value=CELL.format(i=i), sizing_mode="stretch_width", **options)
        for i in range(count)
    ), sizing_mode="stretch_width")


def measure(page, url, count, options):
    page.goto("about:blank")
    page.add_init_script(COUNT_JS)
    start = time.perf_counter()
    page.goto(url)
    lazy = options is not None and options.get("lazy", False)
    ready = READY[None] if options is None else READY[lazy]
    page.wait_for_function(ready, arg=count, timeout=120_000, polling=10)
    elapsed = time.perf_counter() - start
    client = page.context.new_cdp_session(page)
    client.send("HeapProfiler.collectGarbage")
    client.send("Performance.enable")
    metrics = {m["name"]: m["value"] for m in client.send("Performance.getMetrics")["metrics"]}
    client.detach()
    return elapsed * 1000, metrics["JSHeapUsedSize"] / 1e6, metrics["Nodes"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--port", type=int, default=5861)
    args = parser.parse_args()

    pn.extension()
    routes = {f"/c{i}": (lambda options=options: app(args.count, options)) for i, options in enumerate(CONFIGS.values())}
    server = pn.serve(routes, port=args.port, show=False, threaded=True)
    time.sleep(1)
    rows = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1200, "height": 900})
            for i, (name, options) in enumerate(CONFIGS.items()):
                url = f"http://localhost:{args.port}/c{i}"
                measure(page, url, args.count, options)  # warm up the bundle cache
                samples = [measure(page, url, args.count, options) for _ in range(args.runs)]
                rows.append((name, *(statistics.median(column) for column in zip(*samples, strict=True))))
            browser.close()
    finally:
        server.stop()

    print(f"{args.count} editors per page, median of {args.runs} loads\n")
    print("| Configuration | Ready (ms) | JS heap (MB) | DOM nodes |")
    print("| --- | ---: | ---: | ---: |")
    for name, ms, heap, nodes in rows:
        print(f"| {name} | {ms:.0f} | {heap:.1f} | {nodes:.0f} |")


if __name__ == "__main__":
    main()
