"""Exercise the compiled theme in a browser without live services."""

import subprocess
import sys
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    root = tmp_path_factory.mktemp("site")
    src = root / "docs"
    src.mkdir()
    (src / "conf.py").write_text(
        """project = 'Demo'
html_theme = 'celshast'
html_title = 'Arcade Learning Environment Documentation'
html_baseurl = 'https://docs.test/'
html_theme_options = {
    'versioning': True,
    'source_repository': 'https://github.com/example/demo/',
    'source_branch': 'main',
    'source_directory': 'docs/',
    'gtag': 'test',
    'donations': True,
}
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text(
        "Home\n====\n\n.. toctree::\n\n   guide\n", encoding="utf-8"
    )
    (src / "guide.rst").write_text(
        "Recommendations for a very long page title\n"
        + "=" * 45
        + "\n\n.. toctree::\n   :hidden:\n\n   details\n\n"
        + "Introduction\n------------\n\n"
        + "A line of body text.\n\n" * 30
        + "Installation\n------------\n\n"
        + "Another paragraph.\n\n" * 30,
        encoding="utf-8",
    )
    (src / "details.rst").write_text("Details\n=======\n", encoding="utf-8")
    output = root / "build"
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "dirhtml", src, output],
        check=True,
    )
    return output


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        yield chromium
        chromium.close()


@pytest.fixture
def page(site, browser):
    tab = browser.new_page(
        viewport={"width": 320, "height": 640}, reduced_motion="reduce"
    )
    errors = []
    tab.on("pageerror", lambda error: errors.append(error.stack))

    def serve(route):
        url = urlsplit(route.request.url)
        if url.hostname != "docs.test":
            route.abort()
            return
        path = site / url.path.replace("/main/", "/", 1).lstrip("/")
        if path.is_dir():
            path /= "index.html"
        route.fulfill(path=path)

    tab.route("**/*", serve)
    yield tab
    tab.close()
    assert not errors


def test_drawers_and_keyboard_access(page):
    page.goto("https://docs.test/guide/")
    expect(page.locator(".sidebar-search")).to_be_hidden()
    page.keyboard.press("Tab")
    expect(page.locator(".skip-link")).to_be_focused()
    expect(page.locator(".toc-tree")).to_be_hidden()
    assert page.locator("h1").evaluate(
        "h => h.getBoundingClientRect().top >= "
        "document.querySelector('.content-icon-container').getBoundingClientRect().bottom"
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator(".sidebar-tree [aria-current=page]").count() == 1
    nav = page.locator(".nav-overlay-icon")
    nav.press("Enter")
    expect(page.locator("#site-navigation .drawer-close")).to_be_focused()
    expect(page.locator(".cookie-alert")).to_be_hidden()
    expect(page.locator(".main-container")).to_have_attribute("inert", "")
    expand = page.locator(".toctree-checkbox").first
    expand.press("Space")
    expect(expand).not_to_be_checked()
    expand.press("Escape")
    expect(nav).to_be_focused()
    expect(nav).to_have_attribute("aria-expanded", "false")
    page.locator("#cookie-alert__decline").click()
    toc = page.locator(".toc-overlay-icon")
    toc.click()
    page.locator('.toc-tree a[href="#installation"]').click()
    expect(toc).to_have_attribute("aria-expanded", "false")
    expect(page).to_have_url("https://docs.test/guide/#installation")
    assert page.locator("#installation").evaluate(
        "e => e.getBoundingClientRect().top >= "
        "document.querySelector('.farama-header').getBoundingClientRect().bottom"
    )
    nav.click()
    page.set_viewport_size({"width": 1440, "height": 800})
    expect(page.locator(".main-container")).not_to_have_attribute("inert", "")
    expect(page.locator(".sidebar-overlay")).to_be_hidden()
    expect(page.locator(".toc-tree")).to_be_visible()


def test_theme_and_project_menu_without_storage(page):
    page.add_init_script(
        "Object.defineProperty(window, 'localStorage', {get() {throw Error('blocked')}})"
    )
    page.goto("https://docs.test/guide/")
    page.locator("#cookie-alert__decline").click()
    page.locator(".farama-donate-banner__cancel").click()
    for mode in ["dark", "light", "auto"]:
        page.locator(".theme-toggle").click()
        expect(page.locator("body")).to_have_attribute("data-theme", mode)
    menu = page.locator(".farama-header-menu__btn")
    menu.press("Space")
    expect(page.locator("#farama-close-menu")).to_be_focused()
    page.keyboard.press("Escape")
    expect(menu).to_be_focused()
    expect(menu).to_have_attribute("aria-expanded", "false")


@pytest.mark.parametrize("blocked", [False, True])
def test_search_without_initial_query(page, blocked):
    if blocked:
        page.add_init_script(
            "Object.defineProperty(window, 'localStorage', {get() {throw Error('blocked')}})"
        )
    page.goto("https://docs.test/search/")
    field = page.get_by_role("searchbox", name="Search documentation")
    field.fill("installation")
    field.press("Enter")
    expect(page.locator("#search-results a").first).to_be_visible()
    expect(field).to_have_value("installation")
    assert "/guide/" in page.locator("#search-results a").first.get_attribute("href")
    page.locator("#search-results a").first.click()
    expect(page.locator("article h1")).to_contain_text("Recommendations")
    if not blocked:
        expect(page.locator("article .highlighted").first).to_be_visible()


def test_version_menu(page):
    entries = [
        {"type": "tree", "path": name}
        for name in ["main", "v1.9", "v1.10", "v2.0rc1", "guide", "notes-3.0"]
    ]
    entries.append({"type": "blob", "path": "v3.1"})
    page.route(
        "https://api.github.com/**",
        lambda r: r.fulfill(
            json={"tree": entries}, headers={"Access-Control-Allow-Origin": "*"}
        ),
    )
    page.goto("https://docs.test/main/guide/?q=demo#installation")
    page.locator("#cookie-alert__decline").click()
    button = page.locator(".versions_menu__header")
    expect(button).to_have_text("main (unstable)")
    assert button.evaluate(
        "el => el.getBoundingClientRect().bottom <= "
        "document.querySelector('article h1').getBoundingClientRect().top"
    )
    expect(page.locator(".versions_menu__list")).to_be_hidden()
    button.press("Enter")
    links = page.locator(".versions_menu__list a")
    expect(links).to_have_text(["main (unstable)", "v1.10 (latest)", "v1.9", "v2.0rc1"])
    expect(links.nth(1)).to_have_attribute("href", "/guide/?q=demo#installation")
    expect(links.nth(2)).to_have_attribute("href", "/v1.9/guide/?q=demo#installation")
    links.first.press("Escape")
    expect(button).to_be_focused()
    expect(button).to_have_attribute("aria-expanded", "false")


def test_unavailable_versions_leave_no_empty_control(page):
    page.goto("https://docs.test/guide/")
    expect(page.locator(".versions_menu")).to_be_attached()
    expect(page.locator(".versions_menu__header")).to_be_hidden()
    expect(page.locator(".theme-toggle")).to_be_visible()
