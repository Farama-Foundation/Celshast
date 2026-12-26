"""Check the compiled theme against real Sphinx code blocks in a browser."""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def test_viewcode_layout(tmp_path: Path) -> None:
    """Source listings use the available width while examples stay in the article."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        "import os\n"
        "import sys\n"
        "sys.path.insert(0, os.path.abspath('.'))\n"
        "html_theme = 'celshast'\n"
        "extensions = ['sphinx.ext.viewcode', 'sphinx_copybutton']\n",
        encoding="utf-8",
    )
    long_value = "x" * 130
    (source / "sample.py").write_text(
        f"def example():\n    return {long_value!r}\n", encoding="utf-8"
    )
    (source / "index.rst").write_text(
        "API\n===\n\n.. py:module:: sample\n\n.. py:function:: example()\n\n"
        "Usage\n-----\n\n.. code-block:: text\n\n"
        f"   {'x' * 240}\n",
        encoding="utf-8",
    )
    output = tmp_path / "html"
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "dirhtml", source, output],
        check=True,
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route("https://**/*", lambda route: route.abort())
        page.goto((output / "_modules/sample/index.html").as_uri())
        code = page.locator("article .highlight pre")
        assert page.locator("#example.viewcode-block").count() == 1

        # The old theme made listings narrower at 2160px than at 2159px.
        previous_width = 0
        for width in (375, 1280, 1920, 2159, 2160, 2560):
            page.set_viewport_size({"width": width, "height": 900})
            visible, total = code.evaluate("el => [el.clientWidth, el.scrollWidth]")
            assert visible > previous_width
            previous_width = visible
            assert page.evaluate("document.documentElement.scrollWidth") <= width
            if width == 375:
                assert visible < total
                code.evaluate("el => el.scrollLeft = 100")
                assert code.evaluate("el => el.scrollLeft") > 0
            if width >= 1920:
                assert visible == total

        # A long example on a regular page must not extend into the TOC.
        page.goto((output / "index.html").as_uri())
        assert page.locator(".toc-drawer").is_visible()
        assert code.evaluate("el => el.scrollWidth > el.clientWidth")
        assert page.locator("article .highlight").evaluate(
            "el => el.getBoundingClientRect().right <= "
            "document.querySelector('.toc-drawer').getBoundingClientRect().left"
        )
        # The 44px copy target must fit even on a single-line example.
        for width in (375, 1440):
            page.set_viewport_size({"width": width, "height": 800})
            assert page.locator("article .highlight button.copybtn").evaluate(
                """button => {
                    const box = button.parentElement.getBoundingClientRect();
                    const target = button.getBoundingClientRect();
                    return target.top >= box.top && target.bottom <= box.bottom;
                }"""
            )
        browser.close()
