# Security policy

Stage 1 is a read-only loopback development service, not an authenticated public service. Never expose it via a public tunnel, reverse proxy or port forwarding. Stage 3 must verify external authentication, HTTPS, protected direct routes and origin bypass prevention before private remote publication.

Follow Section 8 of the authoritative specification: canonical root and project containment, safe URL decoding, reject symlinks and hidden/excluded paths, bounded file and tree operations, UTF-8 validation, safe errors, escaped template data, raw HTML disabled, safe links and math configuration, no automatic external resources, restrictive CSP and no-store. Document race protections and residual filesystem assumptions. Serve no generic document-root static route. Use a least-privilege OS account and read-only document access. No secrets or document bodies in logs or reports.

Do not compile TeX or invoke a shell from document requests. Development tests use synthetic data only. Report vulnerabilities privately to the maintainer, without confidential documents or credentials. [Stage 1 verification evidence](docs/reports/S001-stage1-implementation.md)

On Linux, the viewer opens directories and files relative to directory descriptors with `O_NOFOLLOW`, then checks the opened file type and enforces the byte limit. On platforms without those APIs, it checks each component for symlinks or reparse points and compares resolved paths. That fallback requires an administrator-controlled filesystem without untrusted concurrent writers. Keep the root and its ancestors under administrator control on every platform.

The viewer decodes filename URLs once, checks the raw URI when the server supplies it, and excludes names containing residual percent-encoded octets to reject ambiguous double encoding. It accepts literal percent signs outside that pattern. The content security policy permits inline styles for MathJax layout and limits scripts and fonts to the viewer origin. The development entry point logs status codes without request paths or query strings.
