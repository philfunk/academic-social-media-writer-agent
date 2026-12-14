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
