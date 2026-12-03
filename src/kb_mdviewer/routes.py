"""Page routes and safe HTTP error responses."""

import errno
import re
from urllib.parse import unquote_to_bytes

from flask import abort, render_template, request, url_for

from .renderer import INVALID_ESCAPE, render_markdown
from .repository import FileLimitExceeded, ScanLimitExceeded, folder_label


ENCODED_SEPARATOR = re.compile(r"%2f|%5c", re.IGNORECASE)
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "font-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)


def error_page(status, title, message):
    return render_template("error.html", title=title, message=message), status


def register_routes(app, repository):
    @app.before_request
    def validate_url_encoding():
        raw_url = request.environ.get("RAW_URI") or request.environ.get("REQUEST_URI")
        if raw_url is None:
            return
        raw_path = raw_url.split("?", 1)[0]
        if INVALID_ESCAPE.search(raw_path) or ENCODED_SEPARATOR.search(raw_path):
            abort(400)
        try:
            unquote_to_bytes(raw_path).decode("utf-8")
        except UnicodeDecodeError:
            abort(400)

    @app.after_request
    def apply_security_headers(response):
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.endpoint != "static" or response.status_code >= 400:
            response.headers["Cache-Control"] = "private, no-store"
        return response

    @app.get("/")
    def projects():
        return render_template("projects.html", projects=repository.projects())

    @app.get("/projects/<project>/")
    def project(project):
        return render_template("project.html", project=project, tree=repository.tree(project))

    @app.get("/projects/<project>/view/<path:relative_path>")
    def document(project, relative_path):
        parts = relative_path.split("/")
        source = repository.read(project, parts)

        def document_url(path):
            return url_for("document", project=project, relative_path=path)

        return render_template(
            "document.html",
            project=project,
            filename=parts[-1],
            folders=[folder_label(part) for part in parts[:-1]],
            body=render_markdown(source, parts[:-1], document_url),
        )

    @app.errorhandler(400)
    def malformed(_error):
        return error_page(400, "Invalid path", "The requested URL is invalid.")

    @app.errorhandler(404)
    @app.errorhandler(FileNotFoundError)
    @app.errorhandler(NotADirectoryError)
    def missing(_error):
        return error_page(404, "Page not found", "The project or document could not be found.")

    @app.errorhandler(OSError)
    def unreadable(error):
        if error.errno in {errno.ELOOP, errno.ENAMETOOLONG}:
            return missing(error)
        return error_page(403, "Unavailable", "The project or document could not be read.")

    @app.errorhandler(UnicodeDecodeError)
    def invalid_text(_error):
        return error_page(422, "Invalid document encoding", "The document is not valid UTF-8.")

    @app.errorhandler(FileLimitExceeded)
    def file_limit(_error):
        return error_page(413, "Document too large", "The document exceeds the file size limit.")

    @app.errorhandler(ScanLimitExceeded)
    def directory_limit(error):
        return error_page(413, "Directory limit exceeded", str(error))
