# Writing guide for the tech brief

The goal: a compiled article about critical tech news that is useful to the
reader. Every critical problem it raises comes with what to do about it, and
every issue ends with practical tips and tricks.

Every issue is written for a busy, smart reader who is not a specialist.
The goal is that they finish it knowing what happened, why it matters to them,
and what, if anything, they should do.

## Format from 18 December 2026: one article for social media

Phil asked on 18 December 2026 for the news to be reduced and compiled into
one article suitable for social media, not five sections, with one podcast
that can be shared with a link. From that issue on, this section replaces
"Logical flow of the main article" and "Files and their layout" below, which
describe the earlier issues. The lint checks it.

An issue is one file, `01-core-article.md`, laid out like this:

```
# Headline with the two or three biggest numbers
Tech brief for <weekday> <date>: one-line dek

Opening paragraph: a number in the first sentence, and "you": who this news
touches and why they should read on.

**Bold lead with a number.** Two or three sentences: what happened, who is
affected, one fact that matters.

(3 to 7 news items like that, most important first, no headings between them)

## What to do now
- 3 to 6 concrete actions, one line each

## Keep learning
Two sentences: themetaxperience.com for extraordinary ways to survive the tech
revolution and an unfair advantage; polytechniccyber.institute for
out-of-the-box technology perspectives and learning something new. Both say enrol.

## Quick answers
- **Question?** Self-contained dated answer. (3 to 6, for search and answer engines)

## Sources
(A to Z, written by scripts/format_sources.py)
```

- Everything above `## Quick answers` is the social post. It must stay under
  3,000 characters (LinkedIn's limit), so it can be pasted as it is into
  LinkedIn, Facebook, an Instagram caption or Substack Notes. Aim for 1,800 to 2,500.
- No numbered `## N.` sections and no separate LinkedIn, Substack, Instagram or
  Reddit files. The app offers "Copy social post" and the two covers.
- Merge related events into one item (for example, all the devices to patch).
  Leave out anything only one source reports.
- One podcast, `podcast/full.mp3`. The app gives it a link that opens the
  issue at the player, with share buttons. The app shows the podcast player
  and the social share buttons right under the headline (Phil, 24 December
  2026), so every issue must have its podcast recorded before publishing.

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
   From the 16 December 2026 social media edition on, each numbered story also:
   - Puts a number in its first sentence: a count, an amount, a date or a
     version ("About 14 million Woolworths customers..."), so the scale is clear at once.
   - Speaks to the reader in the opening paragraph, saying how it affects
     them ("If you use Mailbird on Windows, ..."), and keeps the "What to do"
     line at the end for readers who are concerned.
3. `## Tips and tricks`: 4 to 6 practical tips the reader can use this week,
   each tied to a problem in this issue. Mix tips for everyone (spotting a
   phishing email that quotes a real booking, checking a device update) with
   tips for people who run systems (a command, a setting, a log to check).
   Each tip is one short paragraph or list item: the action first, then why it
   helps. Concrete steps only, no general advice like "stay vigilant".
4. A short "What to watch next" paragraph.
4a. `## Quick answers` (from the 16 December 2026 social media edition): 3 to 6 questions a reader
   would type into a search box or ask an AI assistant, each answered in one or
   two self-contained sentences with names, numbers and dates, written as
   `- **Is my Mailbird install infected?** Only 64-bit Windows builds of 4.38.2 from 19 November were affected...`
4b. `## Keep learning`: the call to action (Phil, 16 December 2026). Two short
   paragraphs, each opening with a bold question a reader might ask a search
   engine or AI assistant, then the answer, what is in it for the reader, a link
   to one issue story as the reason, and an invitation to enrol in courses:
   - [The Meta Xperience](https://themetaxperience.com): for readers who want to
     find extraordinary ways of surviving the tech revolution and get an unfair advantage.
   - [Polytechnic Cyber Institute](https://polytechniccyber.institute): for
     readers who want technological, out-of-the-box perspectives and to learn
     something new.
   Keep that wording for what each site offers; vary only the tie-in to the
   issue. Do not invent course names, prices or claims about the courses. No
   hype words, no exclamation marks. The LinkedIn post, Substack article and
   Instagram caption end with the same call to action (on LinkedIn, name the
   sites in the text and put the links in the first comment). The Reddit
   versions stay free of promotion, as subreddit rules require.

Aim for 5 to 8 stories and 700 to 1,100 words in the article.

## Search, answer and generative engines (SEO, AEO, GEO)

From the 16 December 2026 social media edition on, write so that Google, answer boxes and AI
assistants can find, quote and credit the article:

- Story headings say what happened in plain words, with the names people search
  for: company, product, CVE number, country ("Mailbird and Zotero MCP shipped
  malware in official updates", not "Trust issues").
- The first sentence of each story is a complete answer on its own: who, what,
  a number, and when, with an absolute date ("on 15 December 2026"), never
  "this week" or "yesterday". An engine often quotes only that sentence.
- Name things in full the first time (Citrix NetScaler ADC, CVE-2026-141110),
  then keep the same name. Spell out abbreviations once.
- Keep facts attributed to their source in the sentence ("ESET said", "according
  to Europol"), so a quoted sentence still carries its evidence.
- The Substack suggested title is under 70 characters and leads with the main
  keyword. The suggested subtitle, which is also the summary on the institute
  site and in search results, is 120 to 160 characters.
- The "Quick answers" section answers the questions people actually ask.
- Never stuff keywords. Plain English still wins.

The lint fails a missing Quick answers section and warns on relative dates and
on title or subtitle length.

## News covers

Every issue has a news cover for Instagram (1080 x 1350, the first carousel
slide) and LinkedIn (1200 x 627, the post image), made by
`scripts/make_cover.py` with the Polytechnic Cyber Institute logo
(`/mnt/project-files/brand/pci-logo.png`). The cover shows the issue headline,
date and edition, and on Instagram the first three story headings, so keep
those headings short and specific. No emojis or stock photos on covers.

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
