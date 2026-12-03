# Architecture

Proposed design; source implementation pending. Browser → loopback Flask service → validated directory access and Markdown renderer → Jinja HTML response → locally hosted MathJax in browser. Three pages: P1 project list, P2 tree, P3 document. Shared templates and CSS, no permanent HTML or database.

`src/kb_mdviewer/` contains app factory, routes, repository access, rendering, templates and static assets. A configurable document root is read-only and separate from source. Real paths (not display labels) drive lookups. Project directories are discovered dynamically. No parsing of conversation names: the upstream repository writer is a separate future component.

The authentication service, Nginx deployment, repository engine, CLI, browser adapter and common action engine are later stages. No runtime dependency on math-md2pdf. See specification §§3–8 for interfaces, settings and security. Any actual divergence requires documentation and approval where scope changes.
