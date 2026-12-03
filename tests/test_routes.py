import hashlib
import os
from urllib.parse import quote

from kb_mdviewer import repository


PROJECT = "/projects/Riemann%20Hypothesis/"
ZETA = PROJECT + "view/001_Number%20Theory/001_Analytic%20Number%20Theory/Zeta%20Function.md"


def test_s1_a01_projects(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    projects = ["Empty Project", "Quantum Gravity", "Riemann Hypothesis"]
    assert [html.index(f">{name}</a>") for name in projects] == sorted(
        html.index(f">{name}</a>") for name in projects
    )
    assert html.count('<li><a href="/projects/') == 3
    assert "README.md" not in html and ".hidden-project" not in html


def test_s1_a02_recursive_project_tree(client):
    response = client.get(PROJECT)
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    names = ["Number Theory", "Analytic Number Theory", "Zeta Function.md",
             "Algebraic Number Theory", "Class Field Theory", "Artin Reciprocity.md",
             "Hecke L Functions.md", "Introduction.md", "Notes", "General Discussion.md", "Research Plan.md"]
    positions = [html.index(f">{name}</") for name in names]
    assert positions == sorted(positions)
    assert 'class="folder">Number Theory</span><ul>' in html
    assert 'class="folder">Class Field Theory</span><ul>' in html
    assert "Quantum Gravity" not in html and "reference.txt" not in html


def test_s1_a05_markdown_syntax(client):
    response = client.get(ZETA)
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for markup in ("<h1>The Riemann Zeta Function</h1>", "<strong>Euler product</strong>",
                   "<em>Dirichlet series</em>", "<ul>", "<ol>", "<table>", "<blockquote>",
                   '<pre><code class="language-python">', '<code>zeta(s)</code>'):
        assert markup in html
    assert 'price = &quot;$5&quot;\nformula = r&quot;$' in html


def test_s1_a08_utf8_bom_and_unicode_names(client, document_root):
    notes = document_root / "Riemann Hypothesis" / "Notes"
    filename = "日本語 Café 100% #1.markdown"
    (notes / filename).write_text("# 日本語の見出し\n\nCafé", encoding="utf-8-sig")
    url = PROJECT + "view/Notes/" + quote(filename)
    assert url in client.get(PROJECT).get_data(as_text=True)
    response = client.get(url)
    assert response.status_code == 200
    assert "<h1>日本語の見出し</h1>" in response.get_data(as_text=True)
    assert "\ufeff" not in response.get_data(as_text=True)
    existing = client.get(PROJECT + "view/Notes/" + quote("日本語 ノート.md"))
    assert existing.status_code == 200 and "UTF-8 と数式" in existing.get_data(as_text=True)


def test_s1_a09_refresh_reflects_changes(client, document_root):
    new_project = document_root / "Live Project"
    new_project.mkdir()
    doc = new_project / "Fresh.md"
    doc.write_text("# Original", encoding="utf-8")
    assert b">Live Project</a>" in client.get("/").data
    assert b">Fresh.md</a>" in client.get("/projects/Live%20Project/").data
    url = "/projects/Live%20Project/view/Fresh.md"
    assert b"<h1>Original</h1>" in client.get(url).data
    doc.write_text("# Updated", encoding="utf-8")
    refreshed = client.get(url)
    assert b"<h1>Updated</h1>" in refreshed.data and b"Original" not in refreshed.data
    doc.unlink()
    assert b"No Markdown documents found." in client.get("/projects/Live%20Project/").data
    assert client.get(url).status_code == 404
    new_project.rmdir()
    assert b"Live Project" not in client.get("/").data


def test_s1_a10_empty_and_missing(client, make_app, tmp_path):
    empty_root = tmp_path / "empty"
    empty_root.mkdir()
    empty = make_app(DOCUMENT_ROOT=empty_root).test_client().get("/")
    assert empty.status_code == 200 and b"No projects found." in empty.data
    empty_project = client.get("/projects/Empty%20Project/")
    assert empty_project.status_code == 200 and b"No Markdown documents found." in empty_project.data
    for url in ("/projects/Missing/", PROJECT + "view/Absent.md"):
        response = client.get(url)
        assert response.status_code == 404 and b"Page not found" in response.data


def test_s1_a11_exclusions_and_symlinks(client, document_root, tmp_path):
    project = document_root / "Riemann Hypothesis"
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "Hidden target.md").write_text("synthetic outside marker", encoding="utf-8")
    (project / ".secret").mkdir()
    (project / ".secret" / "Hidden target.md").write_text("synthetic hidden marker", encoding="utf-8")
    (document_root / "Project link").symlink_to(outside, target_is_directory=True)
    (project / "File link.md").symlink_to(project / "General Discussion.md")
    (project / "Outside.md").symlink_to(outside / "Hidden target.md")
    (project / "Folder link").symlink_to(outside, target_is_directory=True)
    excluded = [".hidden.md", "reference.txt", ".secret/Hidden target.md", "File link.md",
                "Outside.md", "Folder link/Hidden target.md"]
    if hasattr(os, "mkfifo"):
        os.mkfifo(project / "Pipe.md")
        excluded.append("Pipe.md")
    assert b"Project link" not in client.get("/").data
    listing = client.get(PROJECT).get_data(as_text=True)
    for path in excluded:
        assert path.split("/")[0] not in listing
        assert client.get(PROJECT + "view/" + quote(path)).status_code == 404
    assert client.get("/projects/Project%20link/").status_code == 404
    assert client.get("/projects/Project%20link/view/Hidden%20target.md").status_code == 404


def test_s1_a12_rejects_path_escape(client, document_root, monkeypatch):
    (document_root / "Quantum Gravity" / "Sentinel.md").write_text("sibling marker", encoding="utf-8")
    assert client.get("/projects/Quantum%20Gravity/view/Sentinel.md").status_code == 200
    attempts = ["../Quantum%20Gravity/Sentinel.md", "%2e%2e/Quantum%20Gravity/Sentinel.md",
                "%252e%252e/Quantum%20Gravity/Sentinel.md", "%2e%2e%2fQuantum%20Gravity/Sentinel.md",
                "/Quantum%20Gravity/Sentinel.md", "%2fQuantum%20Gravity/Sentinel.md",
                "..%5cQuantum%20Gravity/Sentinel.md", "%ff.md", "x%00.md", "x%zz.md"]
    for use_descriptors in dict.fromkeys((repository.NO_FOLLOW_ACCESS, False)):
        monkeypatch.setattr(repository, "NO_FOLLOW_ACCESS", use_descriptors)
        assert client.get(ZETA).status_code == 200
        for suffix in attempts:
            response = client.get(PROJECT + "view/" + suffix)
            assert response.status_code in {400, 404}, suffix
            assert b"sibling marker" not in response.data and os.fsencode(document_root) not in response.data
        assert client.get("/projects/%2e%2e/view/Quantum%20Gravity/Sentinel.md").status_code in {400, 404}
        assert client.get(PROJECT + "view/001_Number%20Theory//Introduction.md").status_code in {400, 404}


def test_s1_a15_bounded_and_safe_errors(make_app, document_root):
    project = document_root / "Quantum Gravity"
    (project / "Too large.md").write_bytes(b"x" * 33)
    (project / "Exact limit.md").write_bytes(b"x" * 32)
    (project / "Invalid.md").write_bytes(b"bad byte \xff")
    client = make_app(MAX_FILE_BYTES=32, MAX_TREE_DEPTH=1, MAX_TREE_ENTRIES=10).test_client()
    base = "/projects/Quantum%20Gravity/view/"
    for name, status, evidence in (("Too large.md", 413, b"file size limit"),
                                   ("Exact limit.md", 200, b"x" * 32),
                                   ("Invalid.md", 422, b"UTF-8")):
        response = client.get(base + quote(name))
        assert response.status_code == status and evidence in response.data
        assert os.fsencode(document_root) not in response.data and b"Traceback" not in response.data
    assert b"depth limit" in client.get(PROJECT).data
    assert client.get(ZETA).status_code == 413
    shallow = make_app(MAX_TREE_ENTRIES=1).test_client()
    assert shallow.get("/").status_code == 413
    response = shallow.get("/projects/Quantum%20Gravity/")
    assert response.status_code == 413 and b"entry limit" in response.data


def test_s1_a18_source_immutability(client, document_root):
    def snapshot():
        return {
            path.relative_to(document_root): (
                path.stat().st_mtime_ns,
                hashlib.sha256(path.read_bytes()).digest() if path.is_file() else None,
            )
            for path in [document_root, *document_root.rglob("*")]
        }

    before = snapshot()
    for url in ("/", PROJECT, ZETA, ZETA):
        response = client.get(url)
        assert response.status_code == 200
        assert response.headers["Cache-Control"] == "private, no-store"
    assert snapshot() == before
    assert not list(document_root.rglob("*.html"))


def test_s1_a19_numbered_folders_and_unprefixed_documents(client):
    html = client.get(PROJECT).get_data(as_text=True)
    for label in ("Number Theory", "Analytic Number Theory", "Algebraic Number Theory", "Class Field Theory"):
        assert f'<span class="folder">{label}</span>' in html
    assert html.index(">Analytic Number Theory</span>") < html.index(">Algebraic Number Theory</span>")
    for filename in ("General Discussion.md", "Research Plan.md"):
        assert f'href="{PROJECT}view/{quote(filename)}">{filename}</a>' in html
    nested = (PROJECT + "view/001_Number%20Theory/002_Algebraic%20Number%20Theory/"
              "001_Class%20Field%20Theory/Artin%20Reciprocity.md")
    assert nested in html and client.get(nested).status_code == 200
    assert "Uncategorized" not in html


def test_s1_a20_root_only_and_ordinary_folders(client, document_root):
    root_only = client.get("/projects/Quantum%20Gravity/").get_data(as_text=True)
    assert 'class="folder"' not in root_only
    assert "/projects/Quantum%20Gravity/view/Math%20Examples.MARKDOWN" in root_only
    assert client.get("/projects/Quantum%20Gravity/view/Math%20Examples.MARKDOWN").status_code == 200
    folder = document_root / "Riemann Hypothesis" / "Notes" / "Drafts"
    folder.mkdir()
    (folder / "001_Manual.md").write_text("# Manual file", encoding="utf-8")
    html = client.get(PROJECT).get_data(as_text=True)
    assert 'class="folder">Notes</span>' in html and 'class="folder">Drafts</span>' in html
    path = PROJECT + "view/Notes/Drafts/001_Manual.md"
    assert f'href="{path}">001_Manual.md</a>' in html
    assert b"<h1>Manual file</h1>" in client.get(path).data
