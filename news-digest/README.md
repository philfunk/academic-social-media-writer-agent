# Tech brief

A plain-English roundup of critical security, AI and tech news, compiled three
times a week and adapted for LinkedIn, Substack, Instagram and Reddit. The app
shows every issue and lets you copy each platform version with one click.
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

## What is here

| Path | What it does |
| --- | --- |
| `WRITING_GUIDE.md` | Voice, banned words, story order and the file layout of an issue |
| `RUN.md` | The steps a scheduled run follows |
| `scripts/lint_issue.py` | Style check: emojis, dashes, exclamation marks, hype words, stray bold |
| `scripts/build_app.py` | Builds `app/index.html`, one self-contained page with every issue |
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
