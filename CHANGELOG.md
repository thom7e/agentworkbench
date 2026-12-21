# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow tags.

## [0.1.2] - 2026-12-21
### Changed
- Dependencies: `webauthn` 3, `nh3` 0.3.8, `pywebpush` 2.5, dev: `pytest` 9.2, `httpx` 0.29.
- GitHub Actions: `checkout` 7, `setup-python` 7.

## [0.1.1] - 2026-12-21
### Added
- Docker image published to GHCR on every `v*` tag (`ghcr.io/thom7e/agentworkbench`).
- Issue forms, PR template, Dependabot and Code of Conduct.
### Fixed
- Test passkeys used identical credential ids, which broke CI.

## [0.1.0] - 2026-11-02
- First public release.
