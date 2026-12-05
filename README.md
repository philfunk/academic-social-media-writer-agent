# Academic Social Media Writer — Claude Code Agent

A [Claude Code](https://claude.com/claude-code) subagent that writes academically grounded, genuinely human-sounding articles optimized for search engines (SEO), answer engines (AEO), generative engines (GEO), and social media reach.

It turns the "Master-Prompt: Der menschliche akademische Autor für Social Media & Suchmaschinen" into a reusable, auto-triggering agent.

## What it does

The agent writes articles that:

- **Sound genuinely human** — no "AI slop" vocabulary, varied sentence rhythm, active voice, no forced bold emphasis.
- **Meet scholarly standards** — APA 7 citations, precise but plainly explained terminology, claims backed by data.
- **Are built for discovery** — question-style headings answered in the first paragraph, semantic chunking (one concept per paragraph), tables, numbered lists, and an FAQ block that answer engines can quote.
- **Come packaged for social media** — a scroll-stopping hook, a suggested post, a discussion-driving call-to-action, plus a meta title and description.

It writes in **whatever language the user uses** — the original prompt is German, so German requests get German output.

## Quick start

Once installed (see below), just ask:

- "Write a 1200-word SEO article on microplastics for a general audience."
- "Schreib mir einen LinkedIn-Artikel über Habit Stacking, Zielgruppe HR-Manager."
- "Make this text sound human, not like AI, and optimize it for Google."

The agent triggers automatically on those kinds of requests, or you can invoke it explicitly:

```bash
claude "use the academic-social-media-writer agent to draft a post on retrieval-augmented generation"
```

## Installation

### Claude Code (user-level — available in every project)

Copy the agent file into your personal agents directory:

```bash
mkdir -p ~/.claude/agents
cp agents/academic-social-media-writer.md ~/.claude/agents/
```

On Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\agents"
Copy-Item "agents\academic-social-media-writer.md" "$HOME\.claude\agents\"
```

### Claude Code (project-level — shared with a repo)

Copy it into the project's `.claude/agents/` directory and commit it:

```bash
mkdir -p .claude/agents
cp agents/academic-social-media-writer.md .claude/agents/
```

Project-level agents override user-level agents with the same name.

### Verify

Start Claude Code and run `/agents` — `academic-social-media-writer` should appear in the list.

## How it works

The agent is a single Markdown file with YAML frontmatter:

| Field | Purpose |
| --- | --- |
| `name` | The agent's identifier used to invoke it. |
| `description` | Tells the main model *when* to delegate to this agent (this is what drives auto-triggering). |
| `tools` | The tools the agent may use: `Read, Write, Edit, Glob, Grep, WebSearch, WebFetch`. |
| `model` | The model the agent runs on (`sonnet` by default; change to `opus` or `haiku` to taste). |

The body is the system prompt: four rule sets (human style, academic accuracy, search structure, social integration), a fixed output format, and a pre-delivery quality checklist.

## Input parameters

Provide any of these; the agent asks or infers sensible defaults for anything missing:

- **Topic / research question**
- **Target audience** — experts, students, general public
- **Main keywords** — 3–5
- **Desired length** — default ~1000 words
- **Specific data / facts** to include — optional

## Output format

Every article is delivered in exactly this structure:

1. Social media hook & suggested post
2. Meta title & meta description
3. Full article
4. FAQ section
5. References (APA 7)

## Documentation

- [INSTALL.md](INSTALL.md) — detailed install and customization guide
- [USAGE.md](USAGE.md) — examples, prompts, and tips
- [CHANGELOG.md](CHANGELOG.md) — version history
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to propose changes
- [references/master-prompt-original.md](references/master-prompt-original.md) — the original German master prompt, unchanged

## License

[MIT](LICENSE) — use freely, adapt as you like.

## PCI Newsroom dashboard

`dashboard/index.html` is an internal newsroom for the Polytechnic Cyber Institute, published as a private Claude artifact. It:

- suggests subjects tied to PCI's courses, research and Luxembourg/EU regulation, and asks Claude for fresh ones;
- writes articles with this agent's rules (human style, APA 7, question headings, FAQ, hook, CTA);
- scores each draft for SEO, AEO, GEO and style, and lists claims to verify before publishing;
- saves drafts, and publishes to the site's `posts` table (News section, `/blog/<slug>`) through the Lovable connector after an in-page confirmation.
