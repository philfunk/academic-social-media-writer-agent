# Writing guide for the tech brief

The goal: a compiled article about critical tech news that is useful to the
reader. Every critical problem it raises comes with what to do about it, and
every issue ends with practical tips and tricks.

Every issue is written for a busy, smart reader who is not a specialist.
The goal is that they finish it knowing what happened, why it matters to them,
and what, if anything, they should do.

## Voice

- Always English, even when the source is French or another language.
  Translate quotes faithfully and mark them as translated.
- Plain English. If a technical term is needed, explain it in the same sentence
  ("a zero-day, meaning a flaw the vendor had no time to fix before attackers used it").
- Active voice. Name who did what: "Microsoft patched", not "a patch was released".
- Mix short and long sentences. One idea per paragraph.
- Natural transitions: "But", "And", "So", "That matters because". Never "Furthermore",
  "Moreover", "Additionally", "In conclusion".
- State facts with numbers, names, versions and dates. No hype, no speculation dressed as fact.
- If something is unconfirmed, say so plainly ("the company has not confirmed this").

## Banned

`scripts/lint_issue.py` fails an issue that contains any of these.

- Emojis and decorative symbols of any kind, including arrows and check marks.
- Em dashes and en dashes. Use a comma, a full stop, or brackets.
- Exclamation marks.
- More than 5 hashtags on a line. Hashtags belong only on the last line of the
  Instagram caption, and LinkedIn is better without them.
- Bold in the middle of a sentence. Bold is fine as a lead-in label at the start
  of a line ("**Fortinet FortiManager (CVE-2026-147577).** An authentication bypass...").
- These words and phrases: delve, intricate, nuance, realm, moreover, furthermore,
  catalyst, comprehensive, crucial, vital, ever-evolving, tapestry, unlock, unleash,
  revolutionize, game-changer, game-changing, groundbreaking, unparalleled, leverage,
  harness, robust, seamless, cutting-edge, navigate the, in today's, fast-paced,
  it is important to note, it's worth noting, stay tuned, let's dive, buckle up,
  in conclusion, at the end of the day, paradigm, synergy, testament.

## Logical flow of the main article

1. Opening paragraph: the single most important thing this week, in two or three sentences.
2. One section per story, most urgent first. Each story answers in order:
   what happened, who is affected, why it matters, what to do now.
   No source lists inside the stories.
3. `## Tips and tricks`: 4 to 6 practical tips the reader can use this week,
   each tied to a problem in this issue. Mix tips for everyone (spotting a
   phishing email that quotes a real booking, checking a device update) with
   tips for people who run systems (a command, a setting, a log to check).
   Each tip is one short paragraph or list item: the action first, then why it
   helps. Concrete steps only, no general advice like "stay vigilant".
4. A short "What to watch next" paragraph.
5. `## Sources` as the last section: every source of the issue in one list,
   one line each as `- [Headline (Outlet)](link)`, sorted A to Z by that text,
   with no duplicates. `scripts/format_sources.py` does this for you, and the
   same applies to the Substack article.

Aim for 5 to 8 stories and 700 to 1,100 words in the article.

## Files and their layout

Each issue is a folder `tech-news-YYYY-MM-DD/` with five files. The app reads them
by this layout, so keep the headings and separators exactly as shown.

`01-core-article.md`

    # Headline of the issue
    Tech news roundup for the week ending 11 December 2026
    ## The short version
    ...one ## section per story, most urgent first...
    ## Sources
    - [Headline (Outlet)](link), A to Z

`02-linkedin-post.md` (1,300 to 2,500 characters, opening line states the key fact,
ends with one genuine question, links go in the first comment)

    # LinkedIn post
    One line of notes for the person posting.
    ---
    The post text.

`03-substack-article.md`

    # Substack article
    Suggested title: ...
    Suggested subtitle: ...
    Suggested email subject line: ...
    ---
    A short personal intro, then the article.

`04-instagram.md` (6 to 8 slides; slide 1 is the cover, each middle slide is one
story with a short first line as the title and at most 40 words; the last slide
says what to do now; caption under 2,200 characters)

    # Instagram carousel and caption
    One line of notes.
    ## Slide text
    **Slide 1 (cover)**
    Title line
    Body lines
    **Slide 2**
    ...
    ## Caption
    Caption text.
    #tag #tag #tag

`05-reddit-post.md` (one version per subreddit, factual titles under 300 characters,
no self-promotion, sources as plain links)

    # Reddit post
    One line of notes.
    ---
    ## Version A: r/cybersecurity
    **Title:** ...
    Body.
    ---
    ## Version B: r/technology
    **Title:** ...
    Body.

All versions come from the same facts. Never add a claim to a platform version
that is not in the article.
