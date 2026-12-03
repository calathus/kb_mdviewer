import os
from pathlib import Path
from threading import Thread
from urllib.parse import quote, urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server


@pytest.fixture(scope="session")
def browser():
    with pytest.MonkeyPatch.context() as patch:
        if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ:
            patch.setenv("PLAYWRIGHT_BROWSERS_PATH", "0")
        with sync_playwright() as playwright, playwright.chromium.launch(
            args=["--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"],
        ) as chromium:
            yield chromium


@pytest.fixture
def page(browser):
    with browser.new_context(service_workers="block") as context:
        page = context.new_page()
        page.set_default_timeout(10_000)
        yield page


@pytest.fixture
def serve(make_app):
    servers = []

    def start(**settings):
        server = make_server("127.0.0.1", 0, make_app(**settings))
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        servers.append((server, worker))
        return f"http://127.0.0.1:{server.server_port}"

    yield start
    for server, worker in servers:
        server.shutdown()
        worker.join()
        server.server_close()


def open_zeta(page, home, screenshots=None):
    page.goto(home)
    if screenshots:
        page.screenshot(path=screenshots / "P1-projects.png")
    page.get_by_role("link", name="Riemann Hypothesis", exact=True).click()
    if screenshots:
        page.screenshot(path=screenshots / "P2-document-tree.png")
    page.get_by_role("link", name="Zeta Function.md", exact=True).click()


def test_s1_a03_opens_nested_document(page, serve):
    page.goto(serve())
    page.get_by_role("link", name="Riemann Hypothesis", exact=True).click()
    page.get_by_role("link", name="Artin Reciprocity.md", exact=True).click()
    expect(page.locator(".filename")).to_have_text("Artin Reciprocity.md")
    expect(page.locator("article h1")).to_have_text("Artin Reciprocity")
    expect(page.locator(".breadcrumbs li")).to_have_text(
        ["Projects", "Riemann Hypothesis", "Number Theory", "Algebraic Number Theory", "Class Field Theory"]
    )
    assert "001_Number%20Theory/002_Algebraic%20Number%20Theory/001_Class%20Field%20Theory/" in page.url


def test_s1_a04_browser_navigation_and_direct_url(page, serve):
    home = serve()
    open_zeta(page, home)
    document_url = page.url
    page.go_back()
    expect(page.get_by_role("heading", name="Riemann Hypothesis", exact=True)).to_be_visible()
    page.go_forward()
    expect(page.locator(".filename")).to_have_text("Zeta Function.md")
    page.get_by_role("link", name="Back to project documents").click()
    page.get_by_role("link", name="Projects", exact=True).click()
    expect(page.get_by_role("heading", name="Projects", exact=True)).to_be_visible()
    assert page.goto(document_url).ok
    assert page.reload().ok
    expect(page.locator("article h1")).to_have_text("The Riemann Zeta Function")


def test_s1_a06_visible_inline_and_display_math(page, serve):
    path = os.environ.get("MDVIEWER_TEST_SCREENSHOTS")
    screenshots = Path(path) if path else None
    home = serve()
    open_zeta(page, home, screenshots)
    inline = page.locator(".math.inline mjx-container")
    expect(inline).to_have_count(3)
    display = page.locator(".math.block mjx-container[display=true]")
    expect(display).to_have_count(3)
    page.evaluate("MathJax.startup.promise")
    for formula in inline.all():
        expect(formula).to_be_visible()
        assert formula.evaluate("element => getComputedStyle(element).display").startswith("inline")
        assert "$" not in formula.locator("..").text_content()
    for formula in display.all():
        expect(formula).to_be_visible()
        assert "$" not in formula.locator("..").text_content()
    expect(page.locator("mjx-mfrac").first).to_be_visible()
    expect(page.locator("mjx-mtable").first).to_be_visible()
    if screenshots:
        page.evaluate("document.fonts.ready")
        page.screenshot(path=screenshots / "P3-rendered-math.png", full_page=True)
    page.goto(home)
    page.get_by_role("link", name="Quantum Gravity", exact=True).click()
    page.get_by_role("link", name="Math Examples.MARKDOWN", exact=True).click()
    expect(page.locator(".math.block mjx-container[display=true] mjx-mtable")).to_be_visible()
    expect(page.locator(".math.inline mjx-container")).to_be_visible()


def test_s1_a07_math_edge_cases(page, serve, document_root):
    filename = (document_root / "Riemann Hypothesis" / "001_Number Theory" /
                "001_Analytic Number Theory" / "Zeta Function.md")
    with filename.open("a", encoding="utf-8") as doc:
        doc.write("\nInline code `$a$` stays literal.\n\nBroken $\\frac{1}{$ followed by readable text.\n")
    open_zeta(page, serve())
    expect(page.locator(".math.inline mjx-container").first).to_be_visible()
    expect(page.locator("pre code")).to_contain_text(r"$\sum_n n^{-s}$")
    expect(page.get_by_text("$a$", exact=True)).to_be_visible()
    expect(page.get_by_text("The price is $5 and $10. Escaped currency: $12.", exact=True)).to_be_visible()
    expect(page.get_by_text("followed by readable text.")).to_be_visible()
    assert page.locator("pre mjx-container, code mjx-container").count() == 0
    assert page.locator("mjx-merror").count() == 0


def test_s1_a13_hostile_markdown_and_filename(page, serve, document_root):
    filename = "{{7+7}} & hostile.md"
    doc = document_root / "Quantum Gravity" / filename
    doc.write_text(
        '# Literal {{7+7}}\n\n<script>window.executed = true</script>\n\n'
        '<img src="/bogus" onerror="window.executed = true">\n\n'
        '[unsafe](javascript:alert%281%29)\n\n![remote](https://example.invalid/bogus.png)\n\n'
        r'$\href{javascript:alert(1)}{bad}$ $\require{html}\class{bad}{x}$ $x+y$' '\n',
        encoding="utf-8",
    )
    if os.name != "nt":
        (doc.parent / "<em>literal.md").write_text("# Harmless name", encoding="utf-8")
    home = serve()
    page.goto(home)
    page.get_by_role("link", name="Quantum Gravity", exact=True).click()
    if os.name != "nt":
        expect(page.get_by_role("link", name="<em>literal.md", exact=True)).to_be_visible()
        assert page.locator(".document-tree em").count() == 0
    page.get_by_role("link", name=filename, exact=True).click()
    expect(page.locator(".filename")).to_have_text(filename)
    expect(page.locator("article h1")).to_have_text("Literal {{7+7}}")
    expect(page.locator("article mjx-container").last).to_be_visible()
    assert page.locator("article script, article img, article iframe, article [onerror], article a").count() == 0
    assert page.evaluate("typeof window.executed") == "undefined"
    response = page.reload()
    headers = response.headers
    assert "default-src 'none'" in headers["content-security-policy"]
    assert "frame-ancestors 'none'" in headers["content-security-policy"]
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["referrer-policy"] == "no-referrer"


def test_s1_a14_local_assets_with_wan_blocked(page, serve):
    home = serve()
    blocked = []
    local_assets = []

    def only_loopback(route):
        if route.request.url.startswith(home + "/"):
            route.continue_()
        else:
            blocked.append(route.request.url)
            route.abort("blockedbyclient")

    page.route("**/*", only_loopback)
    page.on("response", lambda response: local_assets.append(response.url) if response.ok else None)
    open_zeta(page, home)
    expect(page.locator(".math.block mjx-container").first).to_be_visible()
    assert page.evaluate("getComputedStyle(document.querySelector('.site-header')).borderBottomWidth") == "1px"
    page.evaluate("document.fonts.ready")
    assert any(url.endswith(".woff") for url in local_assets)
    assert any(url.endswith("/viewer.css") for url in local_assets)
    assert any(url.endswith("/ui/safe.js") for url in local_assets)
    assert blocked == []


def test_s1_a16_prefix_mount(page, serve):
    home = serve(URL_PREFIX="/mdviewer/")
    requested = []
    page.on("response", lambda response: requested.append((urlsplit(response.url).path, response.status)))
    open_zeta(page, home + "/mdviewer/")
    expect(page.locator(".math.block mjx-container").first).to_be_visible()
    page.evaluate("document.fonts.ready")
    assert all(path.startswith("/mdviewer/") and status in {200, 304} for path, status in requested)
    assert any(path.endswith(".woff") for path, _ in requested)
    assert page.locator(".breadcrumbs").get_by_role("link", name="Projects").get_attribute("href") == "/mdviewer/"
    links = page.locator("nav a, link[rel=stylesheet]").evaluate_all(
        "nodes => nodes.map(node => node.getAttribute('href'))"
    )
    assert all(href.startswith("/mdviewer/") for href in links)


def test_s1_a17_internal_links_and_unsupported_resources(page, serve, document_root):
    project = document_root / "Riemann Hypothesis"
    with (project / "Research Plan.md").open("a", encoding="utf-8") as doc:
        doc.write('\n[Reference](reference.txt) ![Draft diagram](figure.png)\n'
                  '[Hidden](.hidden.md) [Outside](../Quantum%20Gravity/Introduction.md)\n')
    zeta = project / "001_Number Theory" / "001_Analytic Number Theory" / "Zeta Function.md"
    with zeta.open("a", encoding="utf-8") as doc:
        doc.write('\n[General discussion](<../../General Discussion.md>)\n')
    requested = []
    page.on("request", lambda request: requested.append(request.url))
    page.goto(serve())
    page.get_by_role("link", name="Riemann Hypothesis", exact=True).click()
    page.get_by_role("link", name="Research Plan.md", exact=True).click()
    for label in ("Reference", "Hidden", "Outside"):
        expect(page.get_by_text(label, exact=True)).to_be_visible()
        expect(page.get_by_role("link", name=label, exact=True)).to_have_count(0)
    expect(page.get_by_text("[Image unavailable: Draft diagram]", exact=True)).to_be_visible()
    page.get_by_role("link", name="Zeta Function", exact=True).click()
    expect(page.locator("article h1")).to_have_text("The Riemann Zeta Function")
    page.get_by_role("link", name="General discussion", exact=True).click()
    expect(page.locator("article h1")).to_have_text("General Discussion")
    assert not any(url.endswith(("reference.txt", "figure.png", quote(".hidden.md"))) for url in requested)
