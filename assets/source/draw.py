"""Draw the README pictures from pictures.html.

Needs Playwright, Pillow and Google Chrome. The lettering uses the macOS fonts Iowan Old Style and Avenir Next.
Run it from the repository root: python3 assets/source/draw.py
"""
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "readme"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 900, "height": 1200}, device_scale_factor=2)
    page.goto((HERE / "pictures.html").as_uri())
    page.evaluate("document.fonts.ready")
    for figure in page.locator("figure").all():
        name = figure.get_attribute("id")
        # One figure at a time, at a whole pixel height, so no picture depends on the ones above it.
        page.evaluate("""id => {
            for (const f of document.querySelectorAll("figure")) f.hidden = f.id !== id;
            const f = document.getElementById(id);
            f.style.height = Math.ceil(f.getBoundingClientRect().height) + "px";
        }""", name)
        shot = Image.open(io.BytesIO(figure.screenshot(omit_background=True)))
        shot.save(OUT / f"{name}.webp", quality=92, method=6)
        print(name, shot.size, (OUT / f"{name}.webp").stat().st_size)
    browser.close()
