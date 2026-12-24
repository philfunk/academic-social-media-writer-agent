# Tech brief

A plain-English roundup of critical security, AI and tech news, compiled three
times a week. From 18 December 2026 each issue is one short article that can be
posted on any social platform as it is, with two news covers and one podcast
that has its own share link. Earlier issues also had separate LinkedIn,
Substack, Instagram and Reddit versions. The app shows every issue and copies
any version with one click.
Nothing is posted to social platforms automatically.

## Publishing to the institute website

Each issue has a "Publish to institute News" button. It adds the core article,
as plain paragraphs, to the News page of polytechniccyber.institute (a Lovable
project; News lists the rows of its `public.posts` table, and each post lives at
`/blog/<slug>`). The button only works when the app is open on claude.ai by
someone whose Lovable connector can reach that project. It checks first whether
the issue is already live, shows the title, summary and address, and publishes
only when you press "Publish now". Publishing twice does nothing, because the
slug is unique. The scheduled run never presses it.

To take a post down, ask Claude in the project thread to delete the row by slug.

## Sharing and listening

At the end of every article there is a row of share links (LinkedIn, X, Facebook, Reddit, WhatsApp, Bluesky, email, copy
link). Each one is a plain link to the platform's own share dialog, following
the pattern of [sharingbuttons.io](https://github.com/mxstbr/sharingbuttons.io)
(MIT), so nothing is posted until the reader confirms on that platform and no
tracking scripts load. The link points to the story inside the public app, or
to the institute post once the issue is published there.

Right under each headline sit the podcast player (Listen, Download MP3, Copy podcast link) and the social share buttons; the same share links appear again at the end of the article. "Listen as podcast" reads a story aloud, and "Listen to the whole issue" reads
everything except the source list. The player has pause, back, skip, speed and
voice controls. If the issue folder has pre-rendered audio
(`podcast/full.mp3`; issues before 18 December 2026 also have `podcast/story-N.mp3`), the app plays that. Each issue's podcast has its own share link, `#d-<issue>-article-podcast`, which opens the issue at the player. Otherwise it
uses the browser's built-in speech engine (Web Speech API).

To render the audio with an open-source voice, run
`scripts/make_podcast.py <issue folder>`. It uses Kokoro-82M
([hexgrad/kokoro](https://github.com/hexgrad/kokoro), Apache-2.0) through
[kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT); setup steps are
at the top of the script, and `scripts/get_kokoro.py` fetches the model and
voices from the npm registry (checked against published hashes) where
huggingface.co is blocked. `--dry-run` prints the spoken scripts. When MP3s
exist, the app shows "Download MP3" buttons for each story and the whole issue.

## What is here

| Path | What it does |
| --- | --- |
| `WRITING_GUIDE.md` | Voice, banned words, story order and the file layout of an issue |
| `RUN.md` | The steps a scheduled run follows |
| `scripts/lint_issue.py` | Style check: emojis, dashes, exclamation marks, hype words, stray bold |
| `scripts/build_app.py` | Builds `app/index.html`, one self-contained page with every issue |
| `scripts/make_podcast.py` | Renders an issue as MP3 episodes with the Kokoro open-source voice |
| `app/template.html` | The app's page; the build drops the issue data into it |
| `issues/` | Issue folders (`tech-news-YYYY-MM-DD/`) kept in the repo as examples |

## Use it

```bash
python news-digest/scripts/lint_issue.py news-digest/issues/tech-news-2026-12-11
python news-digest/scripts/build_app.py            # writes news-digest/app/index.html
python news-digest/scripts/build_app.py --issues /mnt/project-files --out /tmp/tech-brief/index.html
python -m pytest news-digest/tests
```

Open `app/index.html` in a browser. It needs no server and no internet
connection apart from the web fonts.

## Schedule

A Claude scheduled task runs `RUN.md` every Monday, Wednesday and Friday at
06:46 Luxembourg time (GMT+1 in winter). The time is set in the scheduled task and mirrored in
`SCHEDULE` in `scripts/build_app.py`, which the app uses to show the next run.
