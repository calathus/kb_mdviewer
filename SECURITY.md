# Security policy

Stage 1 is a read-only loopback development service, not an authenticated public service. Never expose it via a public tunnel, reverse proxy or port forwarding. Stage 3 must verify external authentication, HTTPS, protected direct routes and origin bypass prevention before private remote publication.

Follow Section 8 of the authoritative specification: canonical root and project containment, safe URL decoding, reject symlinks and hidden/excluded paths, bounded file and tree operations, UTF-8 validation, safe errors, escaped template data, raw HTML disabled, safe links and math configuration, no automatic external resources, restrictive CSP and no-store. Document race protections and residual filesystem assumptions. Serve no generic document-root static route. Use a least-privilege OS account and read-only document access. No secrets or document bodies in logs or reports.

Do not compile TeX or invoke a shell from document requests. No document writes. Development tests use synthetic data only. Report vulnerabilities privately to the maintainer, without confidential documents or credentials. Security implementation and review are pending S001; this policy is not evidence of enforcement.
