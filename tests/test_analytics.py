"""Check rendered analytics setup, consent choices, and loader ordering."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from bs4 import BeautifulSoup


@pytest.fixture(scope="module", params=[True, False])
def analytics_pages(tmp_path_factory, request):
    root = tmp_path_factory.mktemp("analytics")
    source = root / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        "project = 'Analytics test'\nhtml_theme = 'celshast'\n"
        + ("html_theme_options = {'gtag': 'G-TEST123'}\n" if request.param else ""),
        encoding="utf-8",
    )
    (source / "index.rst").write_text(
        "Home\n====\n\n.. toctree::\n\n   second\n", encoding="utf-8"
    )
    (source / "second.rst").write_text("Second\n======\n", encoding="utf-8")
    output = root / "html"
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "html", str(source), str(output)],
        check=True,
        capture_output=True,
        text=True,
    )
    return request.param, [
        BeautifulSoup((output / name).read_text(encoding="utf-8"), "html.parser")
        for name in ("index.html", "second.html")
    ]


@pytest.mark.parametrize(
    "stored,choice,blocked,expected_requests",
    [
        (None, None, False, 0),
        (None, "cookie-alert__decline", False, 0),
        (None, "cookie-alert__accept", False, 1),
        ("false", None, False, 0),
        ("true", None, False, 1),
        (None, "cookie-alert__decline", True, 0),
        (None, "cookie-alert__accept", True, 1),
    ],
)
def test_analytics_consent(analytics_pages, stored, choice, blocked, expected_requests):
    configured, pages = analytics_pages
    for page in pages:
        scripts = [s for s in page.select("script") if "acceptedCookieAlert" in s.text]
        if not configured:
            assert not scripts
            assert "googletagmanager.com" not in str(page)
            continue
        assert len(scripts) == 1
        assert scripts[0].parent.name == "head"
        result = subprocess.run(
            ["node", str(Path(__file__).with_name("analytics-consent.cjs"))],
            input=json.dumps(
                dict(
                    script=scripts[0].text,
                    stored=stored,
                    choice=choice,
                    blocked=blocked,
                    repeat=True,
                )
            ),
            check=True,
            capture_output=True,
            text=True,
        )
        observed = json.loads(result.stdout)
        assert observed["before"] == (1 if stored == "true" else 0)
        assert len(observed["requests"]) == expected_requests
        assert observed["banner"] is (stored is None)
        if choice:
            assert observed["removed"]
            if not blocked:
                assert observed["stored"] == str(choice.endswith("accept")).lower()
        if expected_requests:
            loader = observed["requests"][0]
            assert (
                loader["src"] == "https://www.googletagmanager.com/gtag/js?id=G-TEST123"
            )
            assert loader["queue"][0][0] == "js"
            assert loader["queue"][1] == ["config", "G-TEST123"]
