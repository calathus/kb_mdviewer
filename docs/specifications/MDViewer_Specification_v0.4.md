# KnowledgeBarn MDViewer — Staged Implementation Specification

| Field | Value |
|---|---|
| Specification | v0.4 — supersedes v0.3; repository naming and development scaffold alignment |
| Date | 2026-12-02 |
| Proposed repository | `kb_mdviewer` |
| Current implementation assignment | **Stage 1 only** |
| Audience | Implementation agent (Codex or equivalent) |

The repository name is `kb_mdviewer` (Python import package `kb_mdviewer`); the separate `math-md2pdf` project keeps its existing name. This revision aligns file paths with the KnowledgeBarn starter layout. All Stage 1 functional requirements and acceptance-test IDs from v0.3 are preserved. The starter provides setup scripts, documentation and seed fixtures, not a working viewer. The implementation agent must complete the dependency manifest, tests, package and startup documentation. Use `deploy/init-dev.sh` or `deploy/init-dev.ps1` as described in INSTALL.md; no Pandoc or TeX installation is required for the viewer. See AGENTS.md for authorization and dependency-download boundaries.

## 1. Purpose and scope

MDViewer is a web service for browsing and reading a server-side collection of Markdown documents organized by project. Mathematical, scientific and technical documents must be readable, including LaTeX equations.

The initial goal is a complete, small, working service, not a general-purpose local Markdown viewer. The project directory structure is the source of truth. The server dynamically generates HTML pages from reusable templates and actual Markdown files. A database, frontend application framework, file upload, editing, login implementation, AI integration and conversion services are not required for Stage 1.

This specification retains the server-side architecture of v0.2 and adds the agreed conversation-title convention as an upstream repository assumption. Stage 1 remains a read-only viewer of an already generated directory tree. No conversation import, title parser, browser extension or folder creation is required now.

## 2. Development stages

| Stage | Goal | Completion criterion |
|---|---|---|
| 1 | Project browser and mathematical Markdown reader | All three page types work with real directory fixtures; required tests pass |
| 2 | Enhanced document reader | Relative assets, heading navigation, improved math compatibility, code highlighting, metadata and reader usability |
| 3 | External authentication and deployment | Administrator-approved Nginx and identity-provider integration; protected routes tested end to end |
| 4 | Repository generation and terminal interface | Separately specified title-convention parser and repository writer, first exercised through a terminal application |
| 5 | Browser extension | Conversation extraction and, later, folder creation/navigation UI hiding the internal naming convention |
| 6 | Common action engine integration | Shared interface for PDF/TeX conversion, repository actions and AI services |

Stage 1 is the only authorized development scope. Stages 2–6 are proposed roadmap items, not approved detailed specifications. Authentication is mandatory before publishing private documents remotely, regardless of stage numbering. Do not expose Stage 1 to the public internet.

## 3. Stage 1 — Repository model

### 3.1 Assumed upstream conversation naming convention

ChatGPT projects are treated as a flat collection of named conversations. KnowledgeBarn will eventually generate a hierarchical repository from their titles. For now, assume that the user follows the convention manually and that the generated directory structure already exists. Stage 1 uses prepared filesystem fixtures representing this output.

- Each ChatGPT project maps to one top-level project directory.
- A folder-definition conversation begins with a literal `*`, followed by one or more three-digit numeric identifiers separated by underscores, an underscore, and a nonempty folder name. For example, `*001_Number Theory` defines folder 001; `*001_002_Algebraic Number Theory` defines child folder 002 within folder 001.
- An ordinary conversation beginning with one or more three-digit identifiers followed by underscores belongs to the folder identified by that full numerical path. The remainder of the title is the document name. For example, `001_002_Class Field Theory` belongs to the child folder defined above.
- **An ordinary conversation without a numerical folder prefix is placed directly under its own project directory.** It is not placed in an `Uncategorized` subfolder or a default numbered folder.
- The numeric components identify sibling folders within their parent; they are not globally unique. The complete path identifies the folder within the project. The convention permits deeper nesting without changing syntax.
- For the assumed filesystem representation, retain the last numeric identifier in each physical folder name, e.g. `001_Number Theory/002_Algebraic Number Theory/`. Strip the full routing prefix from ordinary conversation filenames. Append `.md` to the document name in these examples.

| Conversation title (within Riemann Hypothesis project) | Assumed repository path relative to that project |
|---|---|
| `*001_Number Theory` | `001_Number Theory/` |
| `*001_001_Analytic Number Theory` | `001_Number Theory/001_Analytic Number Theory/` |
| `*001_002_Algebraic Number Theory` | `001_Number Theory/002_Algebraic Number Theory/` |
| `*001_002_001_Class Field Theory` | `001_Number Theory/002_Algebraic Number Theory/001_Class Field Theory/` |
| `001_Introduction` | `001_Number Theory/Introduction.md` |
| `001_001_Zeta Function` | `001_Number Theory/001_Analytic Number Theory/Zeta Function.md` |
| `001_002_Hecke L Functions` | `001_Number Theory/002_Algebraic Number Theory/Hecke L Functions.md` |
| `001_002_001_Artin Reciprocity` | `001_Number Theory/002_Algebraic Number Theory/001_Class Field Theory/Artin Reciprocity.md` |
| `General Discussion` | `General Discussion.md` |
| `Research Plan` | `Research Plan.md` |

The mapping is an architectural assumption, not an implementation assignment for MDViewer. The future repository engine will resolve folder definitions before placing documents, independently of conversation order. Duplicate identifiers, missing parent/target definitions, malformed titles, filename conflicts, stable conversation IDs, rename/move handling and whether folder-definition conversation content is exported as `README.md` require a separate repository specification. Do not silently interpret an unresolved numeric prefix as an unprefixed title. A folder-definition conversation is not an ordinary document in this example.

### 3.2 Physical directory structure consumed by Stage 1

The server takes a single configured document root, independent of application code. Example fixture corresponding to the naming convention above:

```text
/srv/knowledgebarn/documents/       # illustrative, not a required host path
├── Riemann Hypothesis/              # project
│   ├── 001_Number Theory/
│   │   ├── 001_Analytic Number Theory/
│   │   │   └── Zeta Function.md
│   │   ├── 002_Algebraic Number Theory/
│   │   │   ├── 001_Class Field Theory/
│   │   │   │   └── Artin Reciprocity.md
│   │   │   └── Hecke L Functions.md
│   │   └── Introduction.md
│   ├── General Discussion.md        # unprefixed conversation
│   ├── Research Plan.md             # unprefixed conversation
│   └── reference.pdf               # not listed in Stage 1
├── Quantum Gravity/                # project with no subfolders required
│   └── Introduction.md
├── Empty Project/                  # project with no Markdown yet
├── .git/                           # excluded
└── README.md                       # document-root file, not a project
```

Rules:

- Each immediate, non-hidden, real directory under the root represents one project. Display its directory name as the project name. Empty projects are also displayed.
- Recursively enumerate regular `.md` and `.markdown` files (case-insensitive) within the selected project. Preserve all relevant directory levels, including folders containing documents only in deeper descendants.
- Do not list unrelated file types, hidden files/directories or symbolic links. Omit subdirectories without visible Markdown descendants. Do not interpret a Git repository specially.
- Root-level files are not listed as projects. No hard-coded project list, manifest or database is necessary.
- Order project names, child directories and files predictably, using case-insensitive lexicographic order with a deterministic tie-breaker. Directories precede files at each level.
- Use a human-readable display label for numbered subfolders: remove a leading three-digit identifier plus underscore from each subfolder name (e.g. `002_Algebraic Number Theory` displays as `Algebraic Number Theory`). Do not strip prefixes from top-level project names or Markdown filenames. Use actual physical paths for sorting, URL construction, file access and security checks; display labels are never path identifiers. Ordinary directory names without this pattern remain unchanged. Support Japanese, Unicode, spaces and punctuation. Encode each URL segment correctly.
- Display Markdown files directly inside the project at the project level, alongside subfolders. Do not create or infer a folder from a Markdown filename. The viewer must also work with projects having no subfolders and with ordinary manually created directory trees.
- Enumerate on each page request, without persistent indexing or caching. New files and directories become visible after refresh. The application never writes to the document root.
- Document root is required; fail startup clearly if it is missing, invalid or unreadable. An individual inaccessible file/directory must not expose system paths or stack traces; handle gracefully and report the limitation.

## 4. Stage 1 — Three HTML pages

### 4.1 Page P1: Project list (home)

Route: `GET /` (relative to the application's mount point).

```text
KnowledgeBarn — MDViewer

Projects
  [Riemann Hypothesis]
  [Quantum Gravity]
  [Empty Project]
```

Read the document root dynamically. Show each project as an ordinary clickable link to P2. If there are no projects, show a clear empty-state message. No manually entered paths or local file chooser.

### 4.2 Page P2: Project document list

Route: `GET /projects/<project>/`.

```text
KnowledgeBarn — MDViewer
Projects / Riemann Hypothesis

Riemann Hypothesis
  Number Theory/
    Analytic Number Theory/
      Zeta Function.md
    Algebraic Number Theory/
      Class Field Theory/
        Artin Reciprocity.md
      Hecke L Functions.md
    Introduction.md
  General Discussion.md
  Research Plan.md
```

Render a recursive directory tree as nested semantic HTML lists. All visible Markdown files are clickable links to P3. Display the complete hierarchy on the page; collapsible folders are optional only if implemented using simple native HTML and all folders are expanded initially. Include a link back to P1. For an empty project, show `No Markdown documents found.` A nonexistent project returns HTTP 404.

### 4.3 Page P3: Rendered document

Route: `GET /projects/<project>/view/<relative_path>`.

```text
KnowledgeBarn — MDViewer
Projects / Riemann Hypothesis / Number Theory / Analytic Number Theory
Zeta Function.md
--------------------------------------------------
[Rendered Markdown body, including mathematics]
--------------------------------------------------
Back to project documents
```

Read the selected file as UTF-8 (accept optional BOM). Render Markdown headings, paragraphs, lists, emphasis, blockquotes, tables, inline code, fenced code and ordinary safe links. Render inline and display mathematics in the browser. Preserve code and line breaks in fenced examples. Show the filename and directory breadcrumbs outside the document content. Use the same human-readable subfolder labels as P2; links must resolve to the actual numbered paths. Provide working links to P1 and P2 and normal browser back/forward behavior. The heading within the document is not replaced by the filename.

Reloading P3 must read the current original file; no pre-generated HTML is needed. All three pages are full HTML responses, share navigation and stylesheet, and work without JavaScript except for math rendering. Simple responsive CSS is sufficient. No dashboard, modal editor, account menu, SPA routing or advanced toolbar.

Relative links to Markdown files within the same project should resolve to the matching P3 route, including fragments when supported by the Markdown parser. Other relative resources (images, PDF/TeX files, etc.) are explicitly deferred to Stage 2. Do not expose a generic static document directory to make these links work. Render unsupported resources as safe text or a clear placeholder. External http/https links may be followed explicitly; no automatic remote resources or embedded content.

## 5. Stage 1 — Dynamic HTML generation

### 5.1 Request processing

```text
Browser --> Nginx (optional in development) --> MDViewer HTTP service
                                                 |          |
                                            document root  templates
                                                 |          |
                                             Markdown --> HTML response
                                                                |
                                                     browser math renderer
```

For P3:

1. Resolve the project and file path under the configured document root using the path validation policy in Section 8.
2. Read the actual Markdown source with a bounded read and strict UTF-8 decoding.
3. Parse Markdown to safe HTML, preserving math expressions as escaped math tokens/text for the browser renderer. Do not process raw user-authored HTML as executable markup.
4. Supply project name, filename, breadcrumb URLs and rendered content to the document template.
5. Generate and return a complete HTML response with shared CSS and a locally hosted mathematical rendering library.
6. The browser renders inline and display mathematics within the document body. Ordinary navigation and Markdown text must remain usable even if math rendering fails.

“Dynamically generated HTML file” means an HTML document generated in memory and returned for the request. No permanent output HTML file, temporary HTML file or HTML compilation cache is required. If disk-based HTML generation is later desired, specify it separately.

### 5.2 Templates

Suggested template layout:

```text
templates/
  base.html          # document head, stylesheet, site header, content block
  projects.html      # P1
  project.html       # P2 (recursive tree)
  document.html      # P3, math library and document body
  error.html         # readable HTTP errors
```

Conceptual document template (Jinja-style, not complete executable code):

```html
{% extends "base.html" %}
{% block content %}
<nav>{{ breadcrumb }}</nav>
<p class="filename">{{ filename }}</p>
<article id="markdown-document">
  {{ safe_rendered_markdown }}
</article>
<a href="{{ project_url }}">Back to project documents</a>
{% endblock %}
{% block scripts %}
<script src="{{ math_config_url }}" defer></script>
<script src="{{ math_library_url }}" defer></script>
{% endblock %}
```

Use structured escaped breadcrumb links in the real template. The article body is the only designated trusted-HTML slot, populated exclusively by the validated Markdown rendering pipeline. Never mark raw Markdown, filenames, paths or arbitrary request input as trusted HTML. Template autoescaping must remain enabled. The math configuration is application-controlled, not document-controlled.

### 5.3 Markdown and mathematics

Stage 1 required math delimiters: `$...$` for inline and `$$...$$` for display, including multiline display expressions. Example:

```markdown
# The Riemann Zeta Function

For $\Re(s)>1$, define

$$
\zeta(s)=\sum_{n=1}^{\infty}\frac{1}{n^s}.
$$

The Euler product is

$$
\zeta(s)=\prod_{p\text{ prime}}(1-p^{-s})^{-1}.
$$
```

Use a Markdown parser with a math-aware extension, preserving math content before Markdown escaping/emphasis rules can modify it. Do not use a global regex replacement on rendered HTML. Pass only safely escaped math source to the browser library. Never typeset inline/fenced code; ensure escaped dollar signs and ordinary prices such as `The price is $5 and $10.` remain literal. Configure or test delimiter behavior. Support fractions, sums, products, matrices, Greek letters and aligned equations in display math. Math errors should not prevent viewing surrounding text. Disable untrusted commands, arbitrary links/HTML attributes and remote extension loading. Bound macro expansion and rendering complexity. Test actual math output, not merely presence of a library script tag.

Support for `\(...\)` and `\[...\]`, custom macros and equation numbering can be added in Stage 2; do not claim full TeX support in Stage 1. No CDN calls: bundle the library, necessary fonts/extensions and licenses locally, and ensure the fixture renders with WAN access disabled.

## 6. Proposed implementation stack (Stage 1)

The user specified the workflow and template-based mechanism, not a language or framework. The following is the proposed default if the repository has no established stack:

| Component | Proposed default |
|---|---|
| HTTP service | Python 3 + Flask |
| Templates | Jinja (Flask template system) |
| Markdown | markdown-it-py or equivalent, with math token extension and table support |
| Math | Locally bundled MathJax, configured for safe math rendering |
| Styling | Small shared CSS file |
| Production WSGI service | Gunicorn or an appropriate production WSGI server |
| Reverse proxy | Existing Nginx; example config only in Stage 1 |
| Tests | pytest + browser integration test (Playwright or equivalent) |

MathJax is proposed here because the browser is responsible for TeX math rendering; KaTeX is acceptable if it meets the same workflow and tests. If the existing project or `math-md2pdf` already uses a proven rendering approach, reuse the design where practical without modifying or creating runtime dependence on that separate project. Verify actual dependencies and pin versions. Do not introduce React, Vue, a database or a Node production server solely for the proposed design.

## 7. Suggested source tree and configuration

```text
kb_mdviewer/
├── src/kb_mdviewer/
│   ├── __init__.py           # application factory and configuration
│   ├── routes.py             # P1/P2/P3
│   ├── repository.py         # project enumeration, tree, secure file access
│   ├── renderer.py           # Markdown/math rendering and safe links
│   ├── templates/
│   │   ├── base.html
│   │   ├── projects.html
│   │   ├── project.html
│   │   ├── document.html
│   │   └── error.html
│   └── static/
│       ├── viewer.css
│       ├── math-config.js
│       └── vendor/           # math library and licenses
├── tests/
│   ├── fixtures/documents/
│   ├── test_repository.py
│   ├── test_routes.py
│   └── test_browser.py
├── deploy/nginx.example.conf
├── docs/
│   ├── specifications/MDViewer_Specification_v0.4.md
│   └── reports/S001-stage1-implementation.md
├── requirements-dev.txt      # pinned development/build/runtime dependencies
├── README.md
└── THIRD_PARTY_NOTICES.md
```

Proposed configuration:

| Setting | Default / meaning |
|---|---|
| `MDVIEWER_DOCUMENT_ROOT` | Required absolute directory path |
| `MDVIEWER_HOST` | `127.0.0.1` for development |
| `MDVIEWER_PORT` | `8081` as proposed example; configurable |
| `MDVIEWER_MAX_FILE_BYTES` | `2097152` (2 MiB) |
| `MDVIEWER_MAX_TREE_ENTRIES` | `10000` scanned entries per request |
| `MDVIEWER_MAX_TREE_DEPTH` | `32` levels below project |

Limits are provisional and configurable. If a scan reaches a limit, return an explicit error rather than silently hiding documents. The service must support a configured reverse-proxy mount such as `/mdviewer/`; generate links and asset URLs using the framework's mount-aware URL builder. Configure only trusted proxy headers if required and document how the example works. Provide reproducible local setup and launch commands; a developer should be able to point the service at the bundled fixtures, then at an administrator-approved real document root without modifying source code.

## 8. Required security baseline

- Read-only HTTP service; no file upload, edit, delete, shell execution or repository writes. Run with an OS account that has read-only access to documents and no access to unrelated secrets.
- Treat request paths and document content as untrusted. Resolve paths under the configured canonical root. Validate decoded segments; reject traversal (`.` and `..`), absolute paths, backslashes, control characters, hidden segments, invalid encoding and ambiguous double-encoded traversal. Ensure final canonical path is contained in the selected project, using component-aware comparison, not a simple string prefix. Use a documented URL encoding policy for real filenames.
- Reject symlink files and directories, including links inside the root. Protect against path validation/open races using safe descriptor-based no-follow access where available on Linux, or document the residual risk and require a trusted, administrator-controlled filesystem without untrusted concurrent writers. Read regular files only.
- File lookup must use the same visibility rules as the project tree, so excluded files cannot be retrieved using a guessed direct URL. Never serve the document root via generic static routes or Nginx aliases.
- Return HTTP 404 for nonexistent or excluded items, 400/404 for malformed paths, 413 for oversized files, and a suitable safe error for unreadable or invalid UTF-8 data. Do not expose absolute host paths or raw stack traces to the browser. Use bounded directory scans and file reads. Do not log document content or credentials.
- Disable raw HTML in Markdown. Validate link schemes and destination policy. Escape titles and filenames; permit trusted template markup only from a safe renderer. Block scripts, event handlers, malicious URLs, embedded HTML, remote images and automatic network requests. Use security regression tests. Include a restrictive CSP compatible with the chosen math library, documenting any necessary style exceptions, plus `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `Cache-Control: private, no-store` for document and listing pages.
- No built-in authentication. Keep Stage 1 bound to loopback or within a deliberately approved private development environment. Production/public routes, assets and document pages must be protected through the separately configured access-control service before remote publication. Prevent origin bypass. Do not expose via Cloudflare Tunnel without the deployment gate in Stage 3.

## 9. Stage 1 implementation work packages

Implement in sequence and verify each before proceeding.

| ID | Task | Demonstrable result |
|---|---|---|
| S1.1 | Initialize service, configuration, shared templates and fixtures | Local server runs; home route works |
| S1.2 | Implement project enumeration and P1 | All valid top-level projects visible |
| S1.3 | Implement recursive Markdown enumeration and P2 | Directory hierarchy preserved; links lead to document routes |
| S1.4 | Implement secure file access, Markdown rendering, math library and P3 | Clicking a file shows rendered document and actual typeset equations |
| S1.5 | Validate navigation, refresh behavior, errors and security | Required tests pass, including direct malicious requests |
| S1.6 | Document startup, deployment example and report | Another developer can reproduce Stage 1 from a clean checkout |

Do not spend Stage 1 time implementing later-stage features. Work packages are internal to Stage 1, not separate product releases.

## 10. Stage 1 acceptance tests (required)

Use fixtures containing two nonempty projects, one empty project, numbered nested folders at least three levels deep, unnumbered folders, project-root Markdown files representing unprefixed conversations, a project without subfolders, filenames with spaces and Japanese characters, hidden files, non-Markdown files, symlink attempts, math examples and adversarial Markdown. Use temporary fixture roots for mutations. Browser tests must cover real navigation and visible rendered math; HTTP/unit tests alone are insufficient.

| ID | Scenario | Expected result |
|---|---|---|
| S1-A01 | Open home | Actual top-level projects appear; no root-level file or hidden project |
| S1-A02 | Select project | Correct project's files only; recursive hierarchy and sorting preserved |
| S1-A03 | Click nested Markdown | Correct rendered page, filename and breadcrumbs |
| S1-A04 | Navigate back/home; direct document URL | Ordinary links, reload and browser back/forward work |
| S1-A05 | Markdown syntax fixture | Headings, lists, tables, emphasis and code render correctly |
| S1-A06 | Math fixture | Inline and display math visibly typeset; no raw delimiters for valid examples |
| S1-A07 | Math edge cases | Code, escaped currency and prices remain literal; malformed math does not break the document |
| S1-A08 | UTF-8/BOM/Unicode names | Correct text and link resolution, including Japanese and spaces |
| S1-A09 | Add/modify/remove fixture file or project | Listing and rendered content reflect changes on refresh without restart |
| S1-A10 | Empty root/project; missing project/file | Clear empty state or 404, no crash |
| S1-A11 | Hidden items, non-Markdown and symlinks | Not listed and not accessible by direct document requests |
| S1-A12 | Traversal, encoded traversal, sibling escape, absolute path | Rejected; no content outside selected project exposed |
| S1-A13 | Hostile Markdown and malicious filename | No script execution, active URL, raw HTML or template injection |
| S1-A14 | Offline browser / blocked WAN | CSS, fonts and math work with no external requests |
| S1-A15 | Oversized file, invalid UTF-8, tree limit | Bounded processing and safe explanatory error |
| S1-A16 | Run behind a local `/mdviewer/` prefix | All links and static assets use correct paths |
| S1-A17 | Internal Markdown links and unsupported resources | Valid same-project document links work; unsupported resources do not fetch or expose unintended files |
| S1-A18 | Read-only check | No source document or persistent generated HTML is created/modified by navigation |
| S1-A19 | Convention-shaped fixture with numbered nested folders and unprefixed conversations | Human-readable subfolder labels, numeric order and actual numbered-path links work; unprefixed documents appear at project level; no inferred/default folders |
| S1-A20 | Project with only root-level Markdown; ordinary unnumbered nested folders | Both browse and render correctly; viewer does not require a title convention or transform Markdown filenames |

Record each as PASS, FAIL, or NOT RUN with commands and evidence. A test that has not been executed is not a pass. Record any dependency/security limitations. Stage 1 completion requires all mandatory tests to pass unless the user explicitly approves an exception. Stage 1 completion does not imply authenticated production readiness.

## 11. Later stages — roadmap, not current requirements

### Stage 2 — Enhanced reader

Specify relative images and companion file access with the same path and authorization policy, navigable table of contents and deterministic heading IDs, additional LaTeX delimiters, code syntax highlighting, YAML front matter, source display, print layout, theme options and optional local file loading. Search, large-library indexing and collapsible navigation may also be considered. Prioritize based on actual Stage 1 usage; no commitment to every v0.1 feature yet.

### Stage 3 — Authentication and operational deployment

Integrate the independent authentication service with Nginx. Choose the real authentication mechanism, routes and permissions in a separate deployment specification. Verify login, logout/session expiry as applicable, unauthorized direct document/asset requests, HTTPS and origin bypass prevention. No credentials or sessions implemented internally by MDViewer unless separately justified and approved. Stage 1 can be developed alongside the authentication project, but publication of protected material requires successful deployment verification.

### Stage 4 — Repository generation and terminal interface

Specify a separate repository engine that interprets the title convention in Section 3.1, constructs the folder mapping before placing documents, and stores Markdown. Provide a terminal interface first. The writer must handle collisions, unresolved definitions, safe filenames, stable identities and authorized storage in its own specification. No such writer or title parser is implemented in Stage 1.

### Stage 5 — Browser extension

Initially extract conversation titles, project membership and Markdown content and pass them to the repository engine. Eventually expose a hierarchical interface with a New folder operation that creates the corresponding folder-definition conversation, and conversation creation/move operations that assign routing prefixes. The extension hides the internal title convention in its own interface; native ChatGPT titles may still show it. Isolate platform-UI-dependent discovery, extraction, navigation and rename/create operations in an adapter, independent of the hierarchy engine. Actual support for these operations in the current ChatGPT interface must be verified separately; no extension implementation is part of Stage 1.

### Stage 6 — Common action engine

Define a separate service/interface for actions such as AI review and summarization, `math-md2pdf` conversion, and repository storage. The future terminal application, browser extension and MDViewer may be clients of this common interface. No provider SDK, buttons, API contracts or action execution in Stage 1. Keep document access and rendering separate to enable later integration without implementing speculative abstractions.

## 12. Agent instructions and deliverables

1. Inspect the existing repository and summarize its state. Do not overwrite unrelated work. If empty, initialize the minimal project structure.
2. Read this specification in full. Implement **only Stage 1** and follow S1.1–S1.6. Write a short plan, then proceed to implementation; do not stop at a plan or mockup.
3. Use the configured document root and actual Markdown files for all three page types. Prepare fixtures following Section 3, including unprefixed conversations directly under their project. Do not implement a hard-coded demo as the service. Demo fixtures are for testing only. Do not implement conversation-title parsing, repository writing, or browser integration in Stage 1.
4. Keep templates, directory access and Markdown conversion as separate modules. Select and pin minimum dependencies; document choices and licenses. If an existing technology stack differs, explain the decision and retain the specified behavior.
5. Run the required tests. Demonstrate P1 → P2 → P3 using representative mathematical content, and confirm source edits appear after reload. Save screenshots locally in the implementation report if the test environment permits.
6. Deliver source code, fixtures, tests, README, dependency lock/pins, local startup instructions, example Nginx configuration, and `docs/reports/S001-stage1-implementation.md` with actual test results, commands, unresolved issues and deviations.
7. Do not change live Nginx, production authentication, Cloudflare Tunnel, the separate `math-md2pdf` repository or real document files. Do not publish/push/deploy without separate authorization. Stop after Stage 1 and present results for review before implementing Stage 2.

## 13. Decisions and assumptions for review

- User-established: directory-based project list, recursive Markdown listing, rendered document page, dynamic template-based HTML creation, staged development with concrete first stage; folder definitions such as `*001_Number Theory` and `*001_002_Algebraic Number Theory`, ordinary numeric routing prefixes, unprefixed conversations directly under the project, and a future extension UI that hides the naming convention.
- Proposed by specification author: Python/Flask/Jinja and browser MathJax; stage order after Stage 1; routes, port 8081, root configuration names, file/tree limits, inclusion of empty projects, omission of hidden files/symlinks, and in-memory HTML generation instead of writing generated files to disk; three-digit segment width, retaining the local numeric component in physical folder names and hiding it in viewer display labels. The future repository export policies and extension adapter feasibility remain unresolved.
- The actual repository, document root, deployment port, existing md2pdf rendering implementation and authentication configuration have not been inspected or verified. Examples are not live deployment settings.
- Stage 1 intentionally excludes the v0.1 local file chooser, drag/drop, full reader enhancements, asset serving and authentication integration. Reconsider these after the first working service has been reviewed.
