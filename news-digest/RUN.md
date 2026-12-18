# Running an issue

This is the procedure a scheduled run follows (Monday, Wednesday and Friday at
06:46 Luxembourg time). Every issue is written in English, whatever the language
of the sources; translate quotes and say they are translated.
Nothing is ever posted to a social platform. The run produces drafts and the app.

1. Work out today's date (UTC). The issue folder is
   `/mnt/project-files/tech-news-YYYY-MM-DD/`. If it already exists, stop
   unless the person asked for a re-run.
2. Read every earlier issue's article and list the events and source links it
   already covered. This issue covers only what is new. An event that was
   already covered comes back only with a real new development, in one item
   labelled "Update", and says only what changed.
3. Gather news published since the previous issue:
   - The Hacker News front page (https://thehackernews.com/) is the primary source.
     Open every candidate story, not just the headline.
   - AI News (https://www.artificialintelligence-news.com/), for AI releases,
     enterprise AI and AI security stories. Open each article.
   - GeekWire (https://www.geekwire.com/), for cloud, big tech and AI
     infrastructure news.
   - Rest of World (https://restofworld.org/), for technology news outside the
     US and Europe. Use it to keep the issue global.
   - Reuters Technology (https://www.reuters.com/technology/). Reuters blocks
     automated reading, so if the page will not open, find this week's Reuters
     technology stories through web search (Reuters wire copy is republished by
     outlets such as The Star and listed on Techmeme) and cite the reuters.com
     link where one exists.
   - Also read these AI and tech news pages (Phil, 18 December 2026):
     https://techcrunch.com/category/artificial-intelligence/,
     https://techcrunch.com/latest/,
     https://www.reuters.com/technology/artificial-intelligence/ (blocked like
     Reuters Technology, so use web search for the wire copy),
     https://www.unite.ai/, https://news.mit.edu/topic/artificial-intelligence2,
     https://www.wired.com/ (blocks automated reading; use web search for its
     stories), https://www.technewsworld.com/, and for robotics
     https://www.sciencedaily.com/news/computers_math/robotics/ and
     https://news.mit.edu/topic/robotics.
   - Clement Domingo ("SaxX"), French ethical hacker:
     https://fr.linkedin.com/in/clementdomingo. LinkedIn blocks automated
     reading of profiles, so do not log in or work around it. Instead search the
     web for his recent public posts, interviews and the leaks or attacks he has
     flagged (French press such as Journal du Net, Next, Solutions Numeriques and
     Blog du Moderateur quotes him often). Use what he reports as a lead, then
     confirm it with a second source before it goes in the issue.
   - The Cyber Security Hub on LinkedIn:
     https://uk.linkedin.com/company/the-cyber-security-hub. LinkedIn blocks
     automated reading here too, so search the web for what it has shared
     recently and go to the original report behind each post. Cite the original,
     not the LinkedIn post.
   - Then search the web for: actively exploited vulnerabilities, CISA KEV
     additions, major breaches, major AI model releases and AI policy or
     regulation, and large outages. Prefer the original source (vendor advisory,
     company blog, regulator) over aggregators.
4. Filter down to the most valuable news worldwide: only what a reader would
   regret missing. Pick 3 to 7 items, and
   rank every candidate by:
   - Reach: how many people, organisations or countries it affects.
   - Urgency: does a reader need to act now (patch, change a setting, check exposure)?
   - Consequence: does it change rules, markets or how technology is built or used?
   - Confirmation: is it reported by at least two independent sources?
   Actively exploited flaws and major breaches come first, then AI and policy
   events that change what readers should do, then the rest. Cover more than one
   region when the news supports it: an issue that only covers the US is a sign
   the filter missed something. Drop product launches, funding rounds and
   opinion pieces unless they meet the bar above, and leave out anything that
   only one source reports. Check every number, version and date against the source.
5. Compile the selected stories into ONE short article for social media,
   `01-core-article.md`, following "Format from 18 December 2026" in
   `WRITING_GUIDE.md`: an opening paragraph, 3 to 7 bold-lead news items, What to
   do now, Keep learning, Quick answers and Sources, with everything above Quick
   answers under 3,000 characters. Write no other files. (Issues before 18
   December 2026 used the layout below.) Earlier layout: When several sources cover the same event, merge them
   into a single story and list every source under it; never run the same event
   twice. Every story ends with a "What to do" line, and the article has a
   "Tips and tricks" section (see `WRITING_GUIDE.md`). Each numbered story
   opens with a number in its first sentence and tells the reader in the first
   paragraph how it affects them. The article, LinkedIn post, Substack article
   and Instagram caption end with the call to action for themetaxperience.com
   and polytechniccyber.institute (`## Keep learning`); Reddit does not.
   Follow the "Search, answer and generative engines" section of
   `WRITING_GUIDE.md`: searchable headings, a self-contained dated first
   sentence per story, and a `## Quick answers` section. Then derive the four platform versions from that one article, following
   `WRITING_GUIDE.md` and its file layout.
6. Run `python news-digest/scripts/format_sources.py /mnt/project-files/tech-news-YYYY-MM-DD`
   to put every source in one A to Z list at the end of the article and the
   Substack article. Then run `python news-digest/scripts/lint_issue.py /mnt/project-files/tech-news-YYYY-MM-DD`
   and fix every error. It also fails when a heading repeats inside the issue
   or when a source link from an earlier issue appears again without "Update". Re-read the article once for flow: each story should say
   what happened, who is affected, why it matters and what to do.
7. Make the news covers: `python news-digest/scripts/make_cover.py <issue folder>`.
   It writes covers/instagram-cover.png (1080 x 1350) and covers/linkedin-cover.png
   (1200 x 627) with the institute logo from /mnt/project-files/brand/pci-logo.png.
   Look at both images once; the lint fails if they are missing or the wrong size.
   Rebuild the app:
   First record the podcast: `pip install kokoro-onnx soundfile`, then
   `python news-digest/scripts/get_kokoro.py` (fetches and checks the Kokoro model
   and voices into ~/kokoro if they are not there yet), then
   `KOKORO_MODEL=~/kokoro/kokoro-q8.onnx KOKORO_VOICES=~/kokoro/voices.bin python news-digest/scripts/make_podcast.py <issue folder>`.
   It writes one episode, podcast/full.mp3, which the app shares with its own
   link. If it fails, carry on; the app falls back to the browser's voice and
   hides the download buttons.
   When publishing, send index.html plus every audio/<issue id>/*.mp3 and covers/<issue id>/*.png file the
   build copied next to it (publish_files keeps files already on the artifact).
   `python news-digest/scripts/build_app.py --issues /mnt/project-files --out /tmp/tech-brief/index.html`
   then republish it (the artifact is public: pass shared_live "public" and
   artifact_title "Tech brief") to the Tech brief artifact (slug f542eeff-abbc-4bf7-86db-c577d26d470b, which declares the Lovable query_database tool,
   https://claude.ai/artifact/XHasVY4NeRA8x8Acev6EpS) with publish_files, copying the
   file under the working directory first.
8. Do not publish to the institute website. Phil does that with the button in the app.
9. Reply in the project thread with the headline, the 3 most important stories
   in one line each, the app link and the podcast link
   (https://claude.ai/artifact/XHasVY4NeRA8x8Acev6EpS#d-YYYY-MM-DD-article-podcast).
