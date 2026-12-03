"""Application factory for the read-only Markdown viewer."""

import os
import re
from pathlib import Path

from flask import Flask
from werkzeug.exceptions import NotFound
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from .repository import Repository, is_reparse_point
from .routes import register_routes


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DOCUMENT_ROOT=os.environ.get("MDVIEWER_DOCUMENT_ROOT", ""),
        MAX_FILE_BYTES=os.environ.get("MDVIEWER_MAX_FILE_BYTES", "2097152"),
        MAX_TREE_ENTRIES=os.environ.get("MDVIEWER_MAX_TREE_ENTRIES", "10000"),
        MAX_TREE_DEPTH=os.environ.get("MDVIEWER_MAX_TREE_DEPTH", "32"),
        URL_PREFIX=os.environ.get("MDVIEWER_URL_PREFIX", ""),
    )
    if config is not None:
        app.config.update(config)
    for name in ("MAX_FILE_BYTES", "MAX_TREE_ENTRIES", "MAX_TREE_DEPTH"):
        try:
            app.config[name] = int(app.config[name])
        except (TypeError, ValueError):
            raise ValueError(f"MDVIEWER_{name} must be a positive integer.") from None
        if app.config[name] < 1:
            raise ValueError(f"MDVIEWER_{name} must be a positive integer.")
    if app.config["MAX_TREE_DEPTH"] > 64:
        raise ValueError("MDVIEWER_MAX_TREE_DEPTH must be at most 64.")

    root = Path(app.config["DOCUMENT_ROOT"])
    if not root.is_absolute():
        raise ValueError("MDVIEWER_DOCUMENT_ROOT must be an absolute directory path.")
    try:
        if root.is_symlink() or is_reparse_point(root.lstat()) or not root.is_dir():
            raise ValueError("MDVIEWER_DOCUMENT_ROOT must name a real directory.")
        root = root.resolve(strict=True)
        with os.scandir(root):
            pass
    except (OSError, RuntimeError):
        raise ValueError("MDVIEWER_DOCUMENT_ROOT cannot be read.") from None
    checkout = Path(__file__).resolve().parents[2]
    if root == checkout and (checkout / "pyproject.toml").is_file():
        raise ValueError("MDVIEWER_DOCUMENT_ROOT must be separate from the source checkout.")
    app.config["DOCUMENT_ROOT"] = root
    repository = Repository(
        root,
        max_entries=app.config["MAX_TREE_ENTRIES"],
        max_depth=app.config["MAX_TREE_DEPTH"],
        max_file_bytes=app.config["MAX_FILE_BYTES"],
    )

    prefix = app.config["URL_PREFIX"].rstrip("/")
    if prefix and not re.fullmatch(r"(?:/[a-zA-Z0-9_-]+)+", prefix):
        raise ValueError("MDVIEWER_URL_PREFIX must be a URL path such as /mdviewer.")
    if prefix:
        app.wsgi_app = DispatcherMiddleware(NotFound(), {prefix: app.wsgi_app})

    app.url_map.merge_slashes = False
    register_routes(app, repository)
    return app
