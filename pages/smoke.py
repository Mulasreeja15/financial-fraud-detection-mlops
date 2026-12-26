"""Smoke test the built site from its actual GitHub Pages subpath."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

with TemporaryDirectory() as root:
    copytree("public", Path(root) / "financial-fraud-detection-mlops")
    server = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a, **k: SimpleHTTPRequestHandler(*a, directory=root, **k))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            errors, missing = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("response", lambda r: missing.append(r.url) if r.status >= 400 and r.url.startswith(base) and not r.url.endswith("/browser.json") else None)
            page.goto(base + "/financial-fraud-detection-mlops/dashboard.html")
            page.locator("#prediction").wait_for()
            page.wait_for_function("document.querySelector('#prediction').textContent.includes('score')")
            assert page.locator("#impact").inner_text()
            page.locator("#budget").fill("0")
            assert "alerts" in page.locator("#impact").inner_text()
            page.locator("#stress").fill("3")
            assert "score" in page.locator("#prediction").inner_text()
            assert page.request.get(base + "/financial-fraud-detection-mlops/capacity.json").ok
            assert not errors and not missing, (errors, missing)
            browser.close()
    finally:
        server.shutdown()
