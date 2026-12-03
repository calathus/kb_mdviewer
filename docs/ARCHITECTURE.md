# Architecture

Browser → loopback Flask service → validated directory access and Markdown renderer → Jinja HTML response → locally hosted MathJax in the browser. P1 lists projects, P2 shows the directory tree, and P3 renders the selected Markdown document. All three share templates and CSS and generate each HTML response in memory.

`src/kb_mdviewer/` contains app factory, routes, repository access, rendering, templates and static assets. A configurable document root is read-only and separate from source. Real paths (not display labels) drive lookups. Project directories are discovered dynamically. No parsing of conversation names: the upstream repository writer is a separate future component.

The WSGI application can mount at a fixed prefix so it generates correct document and asset URLs. The example Nginx configuration forwards the prefixed request URI on loopback. See specification §§3–8 for interfaces, settings and security.
