# Contributing

Thanks for your interest in improving the Academic Social Media Writer agent. This is a
small, single-file agent, so contributions are easy to make and review.

## What lives where

| File | What to change here |
| --- | --- |
| `agents/academic-social-media-writer.md` | The agent itself — frontmatter and the writing rules. |
| `README.md`, `INSTALL.md`, `USAGE.md` | User-facing documentation. |
| `references/master-prompt-original.md` | The original master prompt — keep unchanged. |
| `CHANGELOG.md` | Record every user-visible change. |

## Editing the agent

The agent is a Markdown file with YAML frontmatter followed by a system prompt.

- Keep the frontmatter valid: `name`, `description`, `tools`, and `model` must stay
  well-formed YAML. A broken frontmatter block stops Claude Code from loading the agent.
- The `description` is what makes the agent auto-trigger. If you change when it should
  fire, update the trigger phrases there.
- Keep the body's four rule sets and the five-part output format intact unless you are
  deliberately changing behavior — those are the point of the agent.

## Proposing a change

1. Fork the repository and create a branch.
2. Make your change and test it locally by copying the agent into `~/.claude/agents/`
   and running a few representative prompts (see `USAGE.md`).
3. Update `CHANGELOG.md` under an "Unreleased" heading.
4. Open a pull request describing what changed and why, with a sample before/after if
   the change affects output.

## Testing checklist

Before submitting, confirm the agent still:

- Loads without error (`/agents` lists it).
- Produces all five output sections.
- Includes at least two question-headings answered in their first paragraph.
- Contains none of the banned words.
- Uses no double-asterisk bold in the article body.
- Responds in the language of the request.
