# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] — 2026-07-31

### Added

- Initial release of the `academic-social-media-writer` Claude Code agent.
- Agent definition (`agents/academic-social-media-writer.md`) with the four rule sets:
  human style (anti-AI-slop), academic accuracy, SEO/AEO/GEO structure, and social
  media integration.
- Fixed five-part output format (hook & post, meta title & description, article, FAQ,
  APA 7 references) and a pre-delivery quality checklist.
- Multilingual behavior — the agent responds in the user's language (German by default
  for the original prompt).
- Documentation: `README.md`, `INSTALL.md`, `USAGE.md`, `CONTRIBUTING.md`.
- `references/master-prompt-original.md` — the original German master prompt, preserved
  unchanged.
- MIT `LICENSE`.
