# Release procedure (human-controlled)

1. Complete tests and the implementation report; inspect actual diffs including untracked files. Obtain explicit human approval. No release if mandatory tests fail without accepted exceptions.
2. Prepare `CHANGELOG.md`, `TESTED.md`, and `docs/releases/<tag>.md` before tagging. Record actual version, test evidence, limitations (including untested Windows/production), and compatibility. Avoid private paths, secrets or real documents.
3. Review and commit the exact approved files, then push the approved branch. Do not use broad staging if unrelated changes exist.
4. Create an annotated tag on the intended approved commit (for example `v0.1.0` after Stage 1). Push only that tag. Do not move an already published tag; use a new tag if correction is required.
5. Publish through the GitHub Releases website using the pushed tag. Paste the checked-in release notes. GitHub generates source archives automatically; no separate archive upload is required unless intentionally distributing build artifacts. GitHub CLI is optional.
6. Verify the release page and compare remote branch and peeled tag hashes using read-only `git ls-remote origin 'refs/heads/main' 'refs/tags/v0.1.0' 'refs/tags/v0.1.0^{}'`. For an annotated tag compare the `^{}` result to the intended commit. No fetch/pull required for this check. A later branch change does not change the release.

The agent may prepare documents and recommend commands, but commits, pushes, tags and publication require explicit authorization. No production deployment follows automatically from a release. Stage 1 is a development-only viewer.
