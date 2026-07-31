# Installation Guide

This agent is a single Markdown file — installing it is just placing that file where Claude Code looks for agents.

## Where agents live

Claude Code discovers subagents in two locations:

| Scope | Location | Availability |
| --- | --- | --- |
| User | `~/.claude/agents/` | Every project on your machine |
| Project | `<repo>/.claude/agents/` | Only that repository (and anyone who clones it) |

If an agent with the same `name` exists in both, the **project** version wins.

## User-level install

### macOS / Linux

```bash
mkdir -p ~/.claude/agents
cp agents/academic-social-media-writer.md ~/.claude/agents/
```

### Windows (PowerShell)

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\agents"
Copy-Item "agents\academic-social-media-writer.md" "$HOME\.claude\agents\"
```

## Project-level install

```bash
mkdir -p .claude/agents
cp agents/academic-social-media-writer.md .claude/agents/
git add .claude/agents/academic-social-media-writer.md
git commit -m "Add academic-social-media-writer agent"
```

## Install straight from GitHub

```bash
git clone https://github.com/<your-username>/academic-social-media-writer-agent.git
cd academic-social-media-writer-agent
cp agents/academic-social-media-writer.md ~/.claude/agents/
```

## Verify the install

1. Launch Claude Code in any project.
2. Run the `/agents` command.
3. Confirm `academic-social-media-writer` is listed.

If it does not appear, check that the file sits directly in an `agents/` directory (not nested deeper) and that the YAML frontmatter at the top is intact.

## Customization

Open `academic-social-media-writer.md` and edit the frontmatter:

- **`model`** — swap `sonnet` for `opus` (higher quality, slower) or `haiku` (faster, cheaper).
- **`tools`** — remove `WebSearch`/`WebFetch` if you never want the agent to browse; keep `Read`/`Write`/`Edit` so it can save drafts to files.
- **`description`** — the more specific this is, the more reliably the main model auto-delegates to the agent. Add or remove trigger phrases to tune when it fires.

Edit the body to change the writing rules — for example, adjust the banned-words list, change the default length, or alter the output structure.

## Uninstall

Delete the file:

```bash
rm ~/.claude/agents/academic-social-media-writer.md
```
