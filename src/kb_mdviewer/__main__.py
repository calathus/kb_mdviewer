"""Run the Stage 1 development service on loopback."""

import os

from werkzeug.serving import WSGIRequestHandler

from . import create_app


class DevelopmentRequestHandler(WSGIRequestHandler):
    def log_request(self, code="-", size="-"):
        # Request targets can carry private document names or query strings.
        self.log("info", "HTTP %s", code)


def main():
    host = os.environ.get("MDVIEWER_HOST", "127.0.0.1")
    if host not in {"127.0.0.1", "::1"}:
        raise SystemExit("MDVIEWER_HOST must be 127.0.0.1 or ::1.")
    try:
        port = int(os.environ.get("MDVIEWER_PORT", "8081"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise SystemExit("MDVIEWER_PORT must be an integer from 1 through 65535.") from None
    try:
        app = create_app()
    except ValueError as error:
        raise SystemExit(str(error)) from None
    app.run(host=host, port=port, debug=False, use_reloader=False, request_handler=DevelopmentRequestHandler)


if __name__ == "__main__":
    main()
