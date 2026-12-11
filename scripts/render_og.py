"""Render docs/assets/images/og.png, the link preview image, from scripts/og_template.html.

Run after changing the template. Uses the system Chromium through Playwright at 1200 by 630 pixels.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "scripts" / "og_template.html"
OUT = ROOT / "docs" / "assets" / "images" / "og.png"


def main() -> int:
    chromium = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium) if chromium else p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.goto(TEMPLATE.resolve().as_uri())
        page.wait_for_function("document.fonts.status === 'loaded'")
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT), type="png", clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        browser.close()
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
