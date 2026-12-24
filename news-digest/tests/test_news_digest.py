import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import build_app  # noqa: E402
import lint_issue  # noqa: E402

SAMPLE = HERE / "issues" / "tech-news-2026-12-11"


def test_sample_issue_is_clean():
    errors, _ = lint_issue.lint_folder(SAMPLE)
    assert errors == []


def test_lint_catches_slop():
    bad = "Big news \U0001F680 this week — a game-changer! We delve in."
    errors, _ = lint_issue.check_text("x.md", bad)
    joined = " ".join(errors)
    for word in ("emoji", "dash", "exclamation", "game-changer", "delve"):
        assert word in joined


def test_lint_allows_lead_in_bold_and_urls():
    text = "**Title:** A plain title\n- **Nvidia.** A filing was late.\nSee https://example.com/a-b!c"
    errors, warnings = lint_issue.check_text("x.md", text)
    assert errors == [] and warnings == []


def test_lint_flags_mid_sentence_bold():
    _, warnings = lint_issue.check_text("x.md", "This is **very** important.")
    assert warnings


def test_build_parses_every_platform(tmp_path):
    out = tmp_path / "index.html"
    issues = build_app.build(HERE / "issues", out)
    issue = next(i for i in issues if i["id"] == "2026-12-11")
    assert issue["title"]
    assert issue["linkedin"]["body"] and issue["linkedin"]["notes"]
    assert issue["substack"]["title"] and issue["substack"]["subject"]
    assert len(issue["instagram"]["slides"]) == 8 and issue["instagram"]["caption"]
    assert [v["subreddit"] for v in issue["reddit"]["versions"]] == ["r/cybersecurity", "r/technology"]
    html = out.read_text(encoding="utf-8")
    assert "__DATA__" not in html
    start = html.index('type="application/json">') + len('type="application/json">')
    data = json.loads(html[start: html.index("</script>", start)])
    assert data["schedule"]["days"] == [1, 3, 5]


def test_news_post_is_plain_text_and_safely_quoted():
    article = (
        "## The short version\n\nA paragraph with **bold**, a [link](https://x.org) and $pci0$.\n\n"
        "- **Item.** One\n- Two\n\n---\nCompiled today. Draft for review."
    )
    post = build_app.news_post("2026-12-11", "A title, with: punctuation's marks", article, "Short summary.")
    assert post["slug"] == "tech-brief-2026-12-11-a-title-with-punctuation-s-marks"
    assert post["excerpt"] == "Short summary."
    assert post["url"].endswith(post["slug"])
    sql = post["insert_sql"]
    assert "Draft for review" not in sql and "**" not in sql and "##" not in sql
    assert "link (https://x.org)" in sql
    # The text contains $pci0$, so the quoting tag must move on to one that does not occur.
    assert "$pci1$" in sql and "ON CONFLICT (slug) DO NOTHING" in sql
    assert "podcast_url" not in sql
    with_pod = build_app.news_post("2026-12-11", "T", article, "S", "https://e.org/#d-2026-12-11-article-podcast")
    assert "podcast_url" in with_pod["insert_sql"] and "#d-2026-12-11-article-podcast" in with_pod["insert_sql"]


def test_slug_cuts_on_a_word_boundary():
    assert build_app.slugify("alpha beta gamma delta", 13) == "alpha-beta"


def test_repeat_check_flags_stories_from_earlier_issues(tmp_path):
    import shutil
    old = tmp_path / "tech-news-2026-12-11"
    new = tmp_path / "tech-news-2026-12-14"
    shutil.copytree(SAMPLE, old)
    shutil.copytree(SAMPLE, new)
    errors, _ = lint_issue.lint_folder(new)
    assert any("already covered in tech-news-2026-12-11" in e for e in errors)
    errors_old, _ = lint_issue.lint_folder(old)
    assert errors_old == []


def test_repeat_check_allows_labelled_updates(tmp_path):
    old = tmp_path / "tech-news-2026-12-11"
    new = tmp_path / "tech-news-2026-12-14"
    for d, body in ((old, "## Fortinet\n\nFirst report. https://example.com/a\n"),
                    (new, "## Fortinet update\n\nUpdate: a fix shipped. https://example.com/a\n\n## Fortinet update\n\nAgain.\n")):
        d.mkdir()
        (d / "01-core-article.md").write_text("# T\n\n" + body, encoding="utf-8")
    errors, _ = lint_issue.check_repeats(new)
    assert not any("already covered" in e for e in errors)
    assert any("heading repeats" in e for e in errors)


def test_format_sources_moves_merges_and_sorts():
    sys.path.insert(0, str(HERE / "scripts"))
    import format_sources
    text = (
        "# T\n\n## One\n\nStory.\n\nSources:\n- [Zeta report (B)](https://z.org)\n- [alpha note (A)](https://a.org)\n\n"
        "## Two\n\nMore.\n\nSources:\n- [Alpha note again (A)](https://a.org/)\n- [Middle (C)](https://m.org)\n\n---\nDraft for review."
    )
    out = format_sources.format_sources(text)
    assert out.count("Sources") == 1 and "## Sources" in out
    sources = out.split("## Sources")[1]
    assert sources.index("alpha note") < sources.index("Middle") < sources.index("Zeta")
    assert "again" not in out
    assert out.rstrip().endswith("Draft for review.")
    assert lint_issue.check_sources("x.md", out) == []
    assert lint_issue.check_sources("x.md", text)


def test_tips_section_required_from_mid_december(tmp_path):
    import shutil
    new = tmp_path / "tech-news-2026-12-16"
    shutil.copytree(SAMPLE, new)
    errors, _ = lint_issue.lint_folder(new)
    assert any("Tips and tricks" in e for e in errors)


STORY_MD = """## The short version

Two things happened.

## 1. Update: Patch the mail server

Attackers use [the flaw](https://example.com/a) now. See https://example.com/b for details.

**Sources:** [Advisory (Vendor)](https://example.com/c)

## 2. A new model

It shipped on Monday. It is faster

## Sources

- [A (B)](https://example.com/a)
"""


def test_split_stories_and_spoken_script():
    stories = build_app.split_stories(STORY_MD)
    assert [s["n"] for s in stories] == [1, 2]
    assert stories[0]["title"] == "Update: Patch the mail server"
    assert stories[0]["summary"] == "Attackers use the flaw now."
    script = stories[0]["script"]
    assert script.startswith("Story 1. Update: Patch the mail server.")
    assert "http" not in script and "Advisory" not in script
    assert stories[1]["script"].endswith("It is faster.")
    full = build_app.full_script("Title", "Dek", STORY_MD)
    assert full.startswith("Tech brief. Title.") and "example.com" not in full and "A (B)" not in full


def test_build_ships_podcast_audio(tmp_path):
    issues = tmp_path / "issues"
    folder = issues / "tech-news-2026-12-11"
    import shutil
    shutil.copytree(SAMPLE, folder)
    (folder / "podcast").mkdir(exist_ok=True)
    (folder / "podcast" / "full.mp3").write_bytes(b"ID3")
    (folder / "podcast" / "story-1.mp3").write_bytes(b"ID3")
    out = tmp_path / "site" / "index.html"
    built = build_app.build(issues, out)
    assert built[0]["audio"] == {"full": "audio/2026-12-11/full.mp3", "stories": {"1": "audio/2026-12-11/story-1.mp3"}}
    assert (tmp_path / "site" / "audio" / "2026-12-11" / "story-1.mp3").is_file()
    assert built[0]["stories"], "sample issue should have numbered stories"


def _write_issue(folder, article, extra=""):
    folder.mkdir(parents=True)
    import shutil
    for key, name in lint_issue.FILES.items():
        shutil.copy(SAMPLE / name, folder / name)
    (folder / lint_issue.FILES["article"]).write_text(article, encoding="utf-8")
    for key in ("linkedin", "substack", "instagram"):
        p = folder / lint_issue.FILES[key]
        p.write_text(p.read_text(encoding="utf-8") + extra, encoding="utf-8")


GOOD_ARTICLE = """# Headline
Tech news roundup for 18 December 2026

## The short version

Short.

## 1. Mailbird shipped malware in official updates

About 64 builds were affected on 15 December 2026. If you use Mailbird on Windows, your PC may be exposed.

What to do: update to 4.39.1.

## Tips and tricks

- **Update.** Do it.

## Quick answers

- **Was my Mac affected?** No, only Windows builds were.
- **Which version fixes it?** Version 4.39.1, released 13 December 2026.
- **Should I change passwords?** Yes, if the update shows an alert.

## Keep learning

See [The Meta Xperience](https://themetaxperience.com) and the [Polytechnic Cyber Institute](https://polytechniccyber.institute).

## Sources

- [A (B)](https://example.com/a)
"""

CTA = "\nthemetaxperience.com polytechniccyber.institute\n"


def test_reader_rules_pass(tmp_path):
    folder = tmp_path / "tech-news-2026-12-18"
    _write_issue(folder, GOOD_ARTICLE, CTA)
    errors = lint_issue.check_reader_rules(folder)
    assert errors == []


def test_reader_rules_catch_missing_number_you_qa_and_cta(tmp_path):
    folder = tmp_path / "tech-news-2026-12-18"
    bad = (GOOD_ARTICLE.replace("About 64 builds were affected on 15 December 2026.", "Some builds were affected.")
           .replace("If you use Mailbird on Windows, your PC may be exposed.", "Windows PCs may be exposed.")
           .replace("## Quick answers", "## Other"))
    _write_issue(folder, bad)
    joined = " ".join(lint_issue.check_reader_rules(folder))
    for word in ("number in the first sentence", "'you'", "Quick answers", "themetaxperience.com"):
        assert word in joined


def test_reader_rules_only_from_18_december(tmp_path):
    folder = tmp_path / "tech-news-2026-12-16"
    _write_issue(folder, GOOD_ARTICLE.replace("## Quick answers", "## Other"))
    errors, _ = lint_issue.lint_folder(folder)
    assert not any("Quick answers" in e for e in errors)


def test_search_hints_warn_on_relative_dates(tmp_path):
    folder = tmp_path / "tech-news-2026-12-18"
    _write_issue(folder, GOOD_ARTICLE.replace("Short.", "It happened this week."), CTA)
    assert any("this week" in w for w in lint_issue.check_search_hints(folder))


def test_cover_sizes_and_lint(tmp_path):
    import shutil
    import make_cover
    from PIL import Image
    folder = tmp_path / "tech-news-2026-12-18"
    shutil.copytree(SAMPLE, folder)
    logo = tmp_path / "logo.png"
    Image.new("RGBA", (400, 170), (212, 175, 55, 255)).save(logo)
    assert lint_issue.check_covers(folder)  # missing covers fail
    make_cover.make(folder, logo)
    assert lint_issue.check_covers(folder) == []
    with Image.open(folder / "covers" / "linkedin-cover.png") as im:
        assert im.size == (1200, 627)


SINGLE = """# 3 devices hacked, Google pays $1 billion
Tech brief for Friday 18 December 2026: the news in one short read

At least 3 security devices were under attack on 17 December 2026. If you run a network, this asks something of you.

**Patch 4 products today.** Attackers are exploiting FortiWeb and Barracuda.

**Google will pay $1 billion** over children's privacy.

**France passed a law on 15 December** covering 15,000 organisations.

## What to do now

- Update your devices.
- Check admin accounts.
- Review Family Link.

## Keep learning

Enrol at [themetaxperience.com](https://themetaxperience.com). Enrol at [polytechniccyber.institute](https://polytechniccyber.institute).

## Quick answers

- **Which devices?** FortiWeb and Barracuda, as of 17 December 2026.
- **How much will Google pay?** $1 billion, under a December 2026 FTC settlement.
- **Who is covered in France?** More than 15,000 organisations.

## Sources

- [Example A (Site A)](https://example.com/a)
- [Example B (Site B)](https://example.com/b)
"""


def single_issue(tmp_path, text=SINGLE, name="tech-news-2026-12-18"):
    from PIL import Image
    folder = tmp_path / name
    (folder / "covers").mkdir(parents=True)
    (folder / "01-core-article.md").write_text(text, encoding="utf-8")
    for fname, size in lint_issue.COVER_SIZES.items():
        Image.new("RGB", size).save(folder / "covers" / fname)
    return folder


def test_single_article_issue_is_clean_without_platform_files(tmp_path):
    errors, warnings = lint_issue.lint_folder(single_issue(tmp_path))
    assert errors == [], errors


def test_single_article_rules(tmp_path):
    bad = SINGLE.replace("**Google will pay $1 billion**", "**Google will pay a lot**").replace("- Review Family Link.\n", "").replace("- Check admin accounts.\n", "")
    bad = bad.replace("## What to do now", "## 1. Numbered\n\nText.\n\n## What to do now")
    errors, _ = lint_issue.lint_folder(single_issue(tmp_path, bad))
    text = " ".join(errors)
    assert "numbered" in text and "Google will pay a lot" in text and "What to do now" in text


def test_single_article_length_limit(tmp_path):
    long = SINGLE.replace("Attackers are exploiting FortiWeb and Barracuda.", "Attackers are exploiting FortiWeb and Barracuda. " * 80)
    errors, _ = lint_issue.lint_folder(single_issue(tmp_path, long))
    assert any("characters" in e for e in errors)


def test_single_article_build_has_one_tab_worth_of_data(tmp_path):
    folder = single_issue(tmp_path)
    (folder / "podcast").mkdir()
    (folder / "podcast" / "full.mp3").write_bytes(b"ID3")
    issue = build_app.load_issue(folder)
    assert issue["format"] == "single"
    assert issue["stories"] == []
    assert issue["highlights"][0] == "Patch 4 products today"
    assert "Quick answers" not in issue["social"] and "themetaxperience.com" in issue["social"]
    assert issue["audio"] == {"full": "audio/2026-12-18/full.mp3", "stories": {}}


def test_earlier_issues_keep_platform_format(tmp_path):
    assert not lint_issue.is_single(tmp_path / "tech-news-2026-12-16-sm")
    assert lint_issue.is_single(tmp_path / "tech-news-2026-12-18")
    assert lint_issue.is_single(tmp_path / "tech-news-2026-12-21-sm")
