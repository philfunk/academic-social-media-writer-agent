# Usage Guide

## Triggering the agent

The agent fires automatically when your request looks like content writing for reach — blog articles, LinkedIn posts, thought-leadership pieces, science communication, SEO articles, or "make this sound human" requests.

You can also invoke it explicitly:

```bash
claude "use the academic-social-media-writer agent to write about X"
```

## Example prompts

### English

- "Write a 1200-word SEO article on microplastics in drinking water for a general audience. Keywords: microplastics, drinking water, health risks, filtration."
- "Draft a LinkedIn thought-leadership post on why most OKR rollouts fail. Audience: engineering managers."
- "Take this rough draft and rewrite it so it sounds human and ranks on Google."

### German

- "Schreib mir einen LinkedIn-Artikel über Habit Stacking, Zielgruppe HR-Manager, ca. 1000 Wörter."
- "Verfasse einen wissenschaftlich fundierten Blogartikel über Schlafhygiene für die breite Öffentlichkeit."

## Getting the best results

Give the agent as much of this as you can up front — it will ask or assume defaults otherwise:

| Parameter | Example |
| --- | --- |
| Topic / research question | "Does intermittent fasting improve metabolic health?" |
| Target audience | "General public, health-curious, no medical background" |
| Main keywords (3–5) | "intermittent fasting, metabolic health, insulin sensitivity" |
| Desired length | "~1000 words" |
| Specific data / facts | "Cite the 2019 NEJM review; mention the 16:8 protocol" |

## What you get back

Every article arrives in the same five-part structure:

1. **Social media hook & suggested post** — a provocative question, surprising statistic, or bold thesis, plus a ready-to-paste post.
2. **Meta title & meta description** — for the page's `<title>` and meta description tags.
3. **Full article** — one H1, question-style H2/H3s answered up front, one concept per paragraph, tables and numbered lists where useful.
4. **FAQ section** — 3–5 questions with short, direct answers.
5. **References (APA 7)** — whenever sources are used or provided.

## Quality guarantees baked in

Before delivering, the agent checks itself:

- No banned "AI slop" words slipped through.
- At least two headings are phrased as questions and answered in their first paragraph.
- Hook, CTA, FAQ, meta title, and meta description are all present.
- No double-asterisk bold emphasis inside the article body.

## Saving drafts to a file

Because the agent has `Write` and `Edit` tools, you can ask it to save output:

```bash
claude "use the academic-social-media-writer agent to write a post on RAG and save it to drafts/rag.md"
```
