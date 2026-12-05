"""Optional Chromium verification. Starts its own server and isolated SQLite file."""

import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright

from app.domain import ROOT


def main():
    with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        url = f"http://127.0.0.1:{port}"
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
            cwd=ROOT,
            env=dict(os.environ, CAREERLENS_DB=str(Path(tmp) / "browser.sqlite")),
            stdout=subprocess.DEVNULL,
        )
        try:
            for _ in range(100):
                try:
                    with urlopen(url, timeout=1):
                        break
                except OSError:
                    time.sleep(0.1)
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=os.getenv("CHROMIUM_BIN") or None,
                    args=["--no-sandbox"],
                )
                page = browser.new_page(viewport={"width": 1440, "height": 1000})
                errors = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(url)
                expect(page.locator(".big")).to_have_text("127")
                page.screenshot(path=str(ROOT / "docs/studio.png"))
                page.locator("#hours").fill("0")
                page.locator("#solve").click()
                expect(page.locator("#plan")).to_contain_text("0 newly eligible")
                page.locator("#hours").fill("40")
                page.locator("#solve").click()
                expect(page.locator(".big")).to_have_text("127")
                page.locator("#tryPlan").click()
                expect(page.locator("#delta")).to_contain_text("Newly eligible")
                page.locator("#amode").select_option("Remote")
                page.locator("#simulate").click()
                expect(page.locator("#delta")).to_contain_text("Outside scope")
                page.screenshot(path=str(ROOT / "docs/simulator.png"))
                page.locator('[data-nav="2"]').click()
                page.locator("#q").fill("airflow and cooling")
                page.locator("#search").click()
                page.locator("[data-rate]").first.click()
                expect(page.locator("#notice")).to_have_text("Feedback recorded.")
                page.locator("[data-save]").first.click()
                expect(page.locator("#notice")).to_have_text(
                    "Job saved to your shortlist."
                )
                page.locator('[data-nav="3"]').click()
                page.locator('[data-prompt="Show saved jobs"]').click()
                expect(page.locator("#transcript")).to_contain_text("CL-")
                page.locator('[data-nav="4"]').click()
                expect(page.locator("svg rect")).to_have_count(16)
                page.locator('[data-nav="5"]').click()
                expect(page.locator("#eval")).to_contain_text("Unknown tool")
                page.locator("#profileLink").click()
                page.locator("#interest").fill("Industrial robotics")
                page.locator("#apply").click()
                expect(page.locator("#notice")).to_contain_text("Profile saved")
                page.reload()
                page.locator("#profileLink").click()
                expect(page.locator("#interest")).to_have_value("Industrial robotics")
                page.set_viewport_size({"width": 390, "height": 844})
                page.locator('[data-nav="0"]').click()
                expect(page.locator(".big")).to_have_text("127")
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                assert not errors, errors
                browser.close()
                print("Desktop and mobile smoke passed.")
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    main()
