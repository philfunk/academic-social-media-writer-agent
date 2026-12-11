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
